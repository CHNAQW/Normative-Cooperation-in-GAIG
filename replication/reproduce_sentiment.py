"""Reproduce sentiment results from the repository's public data, offline."""

import argparse
import csv
import json
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_FLOOR, ROUND_HALF_UP
from pathlib import Path
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
# Actor code -> (directory, first column of the primary and consolidated CSVs, topics).
ACTORS = {
    "China": ("China", "China", 20),
    "US": ("US", "United States", 17),
    "Canada": ("Canada", "Canada", 9),
    "EU": ("EU", "European Union", 31),
    "UNGA": ("UNGA", "Topic label", 15),
    "UNESCO": ("unesco", "UNESCO", 22),
}
CORE_FIELDS = ("Mean sentiment", "Topic probability", "Negative sentiment extreme",
               "Positive sentiment extreme")
TOLERANCE = Decimal("1e-12")
CENT = Decimal("0.01")


def read_csv(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = set(columns).difference(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path}: missing columns {sorted(missing)}")
        return list(reader)


def number(value, location):
    try:
        result = Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{location}: invalid number {value!r}") from exc
    if not result.is_finite():
        raise ValueError(f"{location}: expected a finite number, found {value!r}")
    return result


def require_close(actual, expected, location):
    if abs(actual - expected) > TOLERANCE:
        raise ValueError(f"{location}: {actual} differs from {expected} (tolerance {TOLERANCE})")


@dataclass(frozen=True)
class Topic:
    actor: str
    source_row: int
    zh: str
    en: str
    mean: Decimal
    probability: Decimal
    low: Decimal
    high: Decimal
    reported: Decimal
    items: int

    @property
    def weighted(self):
        return self.probability * self.mean

    @property
    def key(self):
        return self.actor, self.source_row


def load_topics(data):
    topics = []
    for actor, (directory, label_column, count) in ACTORS.items():
        folder = data / directory
        labels = read_csv(folder / "Topic_Labels_Bilingual.csv",
                          ["source_row", "original_topic_label", "english_topic_label"])
        by_row = {int(row["source_row"]): row for row in labels}
        expected_rows = set(range(2, count + 2))
        if len(labels) != count or set(by_row) != expected_rows:
            raise ValueError(f"{actor}: expected one bilingual label for each source row 2–{count + 1}")

        weight_column = {"China": "S matrix", "UNGA": "Weighted sentiment score"}.get(
            actor, "Weighted topic sentiment")
        columns = (label_column, *CORE_FIELDS, weight_column)
        primary = read_csv(folder / "Topic_Sentiment_EN.csv", (*columns, "Item count"))
        consolidated = read_csv(data / "Comparative" / "All_Actors_Sentiment" / f"{actor}_EN.csv", columns)
        if len(primary) != count or len(consolidated) != count:
            raise ValueError(f"{actor}: expected {count} topic rows in both sentiment exports")

        actor_topics = []
        for row_num, (row, reference) in enumerate(zip(primary, consolidated), 2):
            label = by_row[row_num]
            zh, en = label["original_topic_label"], label["english_topic_label"]
            location = f"{actor}, source row {row_num}"
            if not zh or not en or en != row[label_column] or en != reference[label_column]:
                raise ValueError(f"{location}: label disagrees across inventories")
            values = []
            for column in (*CORE_FIELDS, weight_column):
                field = f"{location}, {column}"
                value = number(row[column], field)
                require_close(value, number(reference[column], field), field)
                values.append(value)
            topic = Topic(actor, row_num, zh, en, *values, int(row["Item count"]))
            if not (0 <= topic.probability <= 1 and -1 <= topic.mean <= 1
                    and -1 <= topic.low <= topic.high <= 1):
                raise ValueError(f"{location}: invalid probability, sentiment or extrema")
            require_close(topic.weighted, topic.reported, f"{location}, recomputed weighted sentiment")
            require_close(topic.weighted, number(reference[weight_column], location),
                          f"{location}, consolidated weighted sentiment")
            actor_topics.append(topic)
        require_close(sum(t.probability for t in actor_topics), 1, f"{actor}, sum of probabilities")
        topics.extend(actor_topics)
    return topics


def load_categories(topics):
    columns = ("actor", "source_row", "topic_zh", "category_zh", "category_en", "figure2_panel")
    source = {t.key: t for t in topics}
    categories = {}
    definitions = {}
    for row in read_csv(HERE / "table5_topic_map.csv", columns):
        key = row["actor"], int(row["source_row"])
        if key in categories or key not in source or row["topic_zh"] != source[key].zh:
            raise ValueError(f"Table 5 map: duplicate or unmatched topic at {key}")
        zh, en, panel = row["category_zh"], row["category_en"], row["figure2_panel"]
        if not zh or not en or definitions.setdefault(zh, (en, panel)) != (en, panel):
            raise ValueError(f"Table 5 map: inconsistent category at {key}")
        categories[key] = (zh, en, panel)
    panels = sorted(int(panel) for _, panel in definitions.values() if panel)
    if len(categories) != 66 or len(definitions) != 14 or panels != list(range(1, 10)):
        raise ValueError("Table 5 map: expected 66 topics, 14 categories and Figure 2 panels 1–9")
    return categories


def topic_records(topics, categories):
    records = []
    for t in topics:
        zh, en, panel = categories.get(t.key, ("", "", ""))
        records.append(dict(
            actor=t.actor, source_row=t.source_row, topic_zh=t.zh, topic_en=t.en,
            category_zh=zh, category_en=en, figure2_panel=panel,
            item_count=t.items, mean_sentiment=t.mean, topic_probability=t.probability,
            negative_extreme=t.low, positive_extreme=t.high,
            weighted_sentiment=t.weighted, reported_weighted_sentiment=t.reported,
            calculated_minus_reported=t.weighted - t.reported,
            mean_outside_reported_extrema=int(not t.low <= t.mean <= t.high),
        ))
    return records


def actor_records(topics):
    records = []
    for actor in ACTORS:
        group = [t for t in topics if t.actor == actor]
        low, high = min(t.low for t in group), max(t.high for t in group)
        records.append(dict(
            actor=actor, topics=len(group), probability_sum=sum(t.probability for t in group),
            positive_topics=sum(t.mean > 0 for t in group),
            zero_topics=sum(t.mean == 0 for t in group),
            negative_topics=sum(t.mean < 0 for t in group),
            negative_extreme=low, positive_extreme=high, sentiment_range=high - low,
            sum_weighted_topic_sentiment=sum(t.weighted for t in group),
        ))
    return records


def category_records(topics, categories):
    by_key = {t.key: t for t in topics}
    groups = defaultdict(list)
    for key, category in categories.items():
        groups[category, key[0]].append(by_key[key])

    records = []
    for ((zh, en, panel), actor), group in groups.items():
        mass = sum(t.probability for t in group)
        if mass == 0:
            raise ValueError(f"{actor}, {en}: category has zero probability mass")
        mean = sum(t.weighted for t in group) / mass
        weighted = sum(t.probability * t.weighted for t in group) / mass
        records.append(dict(
            category_zh=zh, category_en=en, figure2_panel=panel, actor=actor,
            topic_count=len(group), source_rows="|".join(str(t.source_row) for t in group),
            probability_mass=mass, negative_extreme=min(t.low for t in group),
            positive_extreme=max(t.high for t in group), category_mean=mean,
            category_weighted_mean=weighted, figure_triangle_x10=10 * weighted,
        ))
    return records


def load_project(folder, actor):
    if actor == "UNGA":
        path = folder / "un(new_renamed).wcyengtopic"
    elif actor == "China":
        path = folder.parent / "Data after theme renamed" / "中国（主题重命名）.wcytopic"
    else:
        pattern = "*.wcyengtopic"
        files = list(folder.rglob(pattern))
        if len(files) != 1:
            raise ValueError(f"{folder}: expected one {pattern} file, found {len(files)}")
        path, = files
    # The Chinese export stores the paragraph scores after the topic model.
    _, separator, body = path.read_text(encoding="utf-8-sig").partition("|")
    if not separator:
        raise ValueError(f"{path}: missing project header")
    decoder = json.JSONDecoder(parse_float=Decimal)
    body = body.lstrip()
    analysis, end = decoder.raw_decode(body)
    body = body[end:].lstrip()
    model, end = decoder.raw_decode(body)
    if actor == "China":
        analysis = decoder.decode(body[end:].lstrip())
    return analysis, model


def chinese_paragraph_scores(analysis, keys):
    lines = analysis["lines"]
    raw = {row["key"]: number(row["s"], f"China, paragraph {row['key']}") for row in lines}
    model_keys = set(keys)
    if len(raw) != len(lines) or not model_keys.issubset(raw):
        raise ValueError("China: paragraph scores must match the model keys uniquely")
    corrections = read_csv(HERE / "china_reconstructed_scores.csv",
                           ("paragraph_key", "archived_score", "reconstructed_score"))
    seen = set()
    for row in corrections:
        key = row["paragraph_key"]
        where = f"China, reconstructed score at {key}"
        if key in seen or key not in model_keys or raw[key] != number(row["archived_score"], where):
            raise ValueError(f"{where}: duplicate key or disagreement with the archived score")
        raw[key] = number(row["reconstructed_score"], where)
        seen.add(key)
    if any(abs(raw[key]) > 50 for key in keys):
        raise ValueError("China: paragraph score outside the scale [-50, 50]")
    return [raw[key] / 50 for key in keys], seen


def paragraph_scores(analysis, actor):
    records = analysis.get("d")
    if not isinstance(records, list) or not records:
        raise ValueError(f"{actor}: missing paragraph records")
    scores = []
    for i, record in enumerate(records, 1):
        if not isinstance(record, list) or len(record) != 4 or not isinstance(record[3], str):
            raise ValueError(f"{actor}, paragraph {i}: missing paragraph score")
        fields = dict(part.split("=", 1) for part in record[3].split(","))
        value = number(fields.get("compound"), f"{actor}, paragraph {i}, compound")
        if not -1 <= value <= 1:
            raise ValueError(f"{actor}, paragraph {i}: compound score outside [-1, 1]")
        scores.append(value)
    return scores


def project_records(data, topics):
    records, all_scores = [], {}
    for actor, (directory, _, count) in ACTORS.items():
        analysis, model = load_project(data / directory, actor)
        theta, texts = model["theta"], model["texts"]
        if model["topic_number"] != count or len(theta) != len(texts) or not texts:
            raise ValueError(f"{actor}: topic model dimensions disagree with the released inventory")
        keys = [text["key"] for text in texts]
        if len(set(keys)) != len(keys):
            raise ValueError(f"{actor}: repeated paragraph key in topic model")
        members = [[] for _ in range(count)]
        for i, weights in enumerate(theta):
            if len(weights) != count or min(weights) < 0:
                raise ValueError(f"{actor}, model row {i}: invalid topic vector")
            require_close(sum(weights), 1, f"{actor}, model row {i}, probability sum")
            members[weights.index(max(weights))].append(i)

        if actor == "China":
            lengths = [text["cut_length"] for text in texts]
            if min(lengths) < 0 or sum(lengths) == 0:
                raise ValueError("China: invalid modelled paragraph lengths")
            total_length = sum(lengths)
            model_scores, reconstructed_keys = chinese_paragraph_scores(analysis, keys)
        else:
            scores = paragraph_scores(analysis, actor)
            all_scores[actor] = scores
            indexes = [int(key) for key in keys]
            if min(indexes) < 0 or max(indexes) >= len(scores):
                raise ValueError(f"{actor}: model refers to a missing paragraph")
            model_scores = [scores[i] for i in indexes]

        group = [t for t in topics if t.actor == actor]
        for k, topic in enumerate(group):
            assigned = members[k]
            where = f"{actor}, topic {k + 1}, source row {topic.source_row}"
            if not assigned or len(assigned) != topic.items:
                raise ValueError(f"{where}: assigned paragraph count disagrees with the public table")
            values = [model_scores[i] for i in assigned]
            probability = bin_mean = assigned_mean = reconstructed_count = None
            if actor == "China":
                probability = sum(n * row[k] for n, row in zip(lengths, theta)) / total_length
                require_close(probability, topic.probability, f"{where}, length-weighted probability")
                assigned_mean = sum(values) / len(values)
                require_close(assigned_mean, topic.mean, f"{where}, assigned-paragraph mean")
                reconstructed_count = sum(keys[i] in reconstructed_keys for i in assigned)
            else:
                # Each distinct two-decimal score contributes once to the topic mean.
                # Rounding to the nearest cent here breaks exact ties toward the greater value.
                bins = {(v * 100 + Decimal("0.5")).to_integral_value(rounding=ROUND_FLOOR) / 100
                        for v in values}
                bin_mean = (sum(bins) / len(bins)).quantize(CENT, rounding=ROUND_HALF_UP)
                require_close(bin_mean, topic.mean, f"{where}, score-bin mean")
            low = min(values).quantize(CENT, rounding=ROUND_HALF_UP)
            high = max(values).quantize(CENT, rounding=ROUND_HALF_UP)
            records.append(dict(
                actor=actor, source_row=topic.source_row, topic_zh=topic.zh, model_topic=k + 1,
                assigned_paragraphs=len(assigned), reported_item_count=topic.items,
                project_score_bin_mean=bin_mean, reported_mean=topic.mean,
                project_length_weighted_probability=probability, reported_probability=topic.probability,
                project_negative_extreme=low, reported_negative_extreme=topic.low,
                project_positive_extreme=high, reported_positive_extreme=topic.high,
                extrema_match=int((low, high) == (topic.low, topic.high)),
                project_assigned_mean=assigned_mean,
                reconstructed_paragraph_count=reconstructed_count,
            ))
    return records, all_scores


def table6_records(all_scores):
    fields = ("positive_extreme", "negative_extreme", "range", "weighted_mean")
    benchmarks = read_csv(HERE / "table6_reported.csv", ("actor", *fields))
    if sorted(r["actor"] for r in benchmarks) != sorted(ACTORS):
        raise ValueError("Table 6 reference must contain one row per actor")
    records = []
    for row in benchmarks:
        actor = row["actor"]
        reported = [number(row[name], f"Table 6, {actor}, {name}") for name in fields]
        count, computed, status = None, [None] * len(fields), "manual_scores_unavailable"
        if actor in all_scores:
            scores = all_scores[actor]
            count = len(scores)
            high = max(scores).quantize(CENT, rounding=ROUND_HALF_UP)
            low = min(scores).quantize(CENT, rounding=ROUND_HALF_UP)
            mean = (sum(scores) / count).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
            computed = [high, low, high - low, mean]
            status = "matches" if computed == reported else "differs"
        record = dict(actor=actor, status=status, paragraph_count=count)
        for name, value, reference in zip(fields, computed, reported):
            record[f"reported_{name}"] = reference
            # The final computed statistic is the mean of archived paragraph compound scores.
            key = "paragraph_mean" if name == "weighted_mean" else name
            record[f"computed_{key}"] = value
        records.append(record)
    return records


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            # Match the precision of the public spreadsheet exports. Residuals retain their own scale.
            writer.writerow({k: format(v, ".15g") if isinstance(v, Decimal) else v for k, v in row.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=HERE.parent / "Data", help="repository Data directory")
    parser.add_argument("--out", type=Path, default=Path("results"), help="output directory (default: results)")
    parser.add_argument("--topics-only", action="store_true", help="use CSV inputs only, skipping native project checks")
    parser.add_argument("--plot", action="store_true", help="also draw the nine category panels (requires matplotlib)")
    args = parser.parse_args()
    try:
        topics = load_topics(args.data_dir)
        categories = load_categories(topics)
        grouped = category_records(topics, categories)
        tables = {"topic_sentiment.csv": topic_records(topics, categories),
                  "actor_summary.csv": actor_records(topics), "category_sentiment.csv": grouped}
        if not args.topics_only:
            checks, scores = project_records(args.data_dir, topics)
            tables["project_topic_check.csv"] = checks
            tables["table6_paragraph_check.csv"] = table6_records(scores)
        # Finish validation and rendering before replacing any previous result files.
        args.out.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=args.out) as tmp:
            stage = Path(tmp)
            for name, rows in tables.items():
                write_csv(stage / name, rows)
            if args.plot:
                from plot_sentiment import draw_figure
                draw_figure(grouped, stage / "figure2_from_public_topics.png")
            for file in stage.iterdir():
                file.replace(args.out / file.name)
    except (OSError, ValueError, KeyError, ImportError) as exc:
        parser.exit(1, f"Reproduction failed: {exc}\n")

    print(f"Verified {len(topics)} weighted topic scores across {len(ACTORS)} actors.")
    print(f"Table 5: {len(categories)} mapped topics, {len(topics) - len(categories)} outside the listed categories.")
    if not args.topics_only:
        english = sum(r["project_score_bin_mean"] is not None for r in checks)
        chinese = sum(r["project_assigned_mean"] is not None for r in checks)
        print(f"Project inputs: {english} English topic means and {chinese} Chinese topic means and probabilities verified.")
        print("Table 6: " + ", ".join(f"{r['actor']}={r['status']}" for r in tables["table6_paragraph_check.csv"]))
    print(f"Results: {args.out.resolve()}")


if __name__ == "__main__":
    main()
