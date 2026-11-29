from pathlib import Path

import pandas as pd

from config import DATA_DIR


# GDELT 2.0 Data format
ID_AND_DATE_FIELDS = {
    "GlobalEventID": "Int64", "Day": "Int64", "MonthYear": "Int64", "Year": "Int64",
    "FractionDate": float,
}

ACTOR_FIELDS = {  # Prefaced by Actor1, Actor2
    "Code": str, "Name": str, "CountryCode": str, "KnownGroupCode": str,
    "EthnicCode": str, "Religion1Code": str, "Religion2Code": str,
    "Type1Code": str, "Type2Code": str, "Type3Code": str,
}
ACTOR_FIELDS_PREFIXES = ["Actor1", "Actor2"]
ACTOR_FIELDS_TOTAL = {
    f"{entity}{field}": dtype
    for entity in ACTOR_FIELDS_PREFIXES
    for field, dtype in ACTOR_FIELDS.items()
}

EVENT_ACTION_FIELDS = {
    "IsRootEvent": "Int64",
    "EventCode": str, "EventBaseCode": str, "EventRootCode": str,
    "QuadClass": "Int64",
    "GoldsteinScale": float,
    "NumMentions": "Int64", "NumSources": "Int64", "NumArticles": "Int64",
    "AvgTone": float,
}

EVENT_GEOGRAPHY_FIELDS = {  # Prefaced by Actor1, Actor2, Action
    "Geo_Type": "Int64",
    "Geo_Fullname": str, "Geo_CountryCode": str,
    "Geo_ADM1Code": str, "Geo_ADM2Code": str,
    "Geo_Lat": float, "Geo_Long": float,
    "Geo_FeatureID": str,
}
EVENT_GEOGRAPHY_FIELDS_PREFIXES = ["Actor1", "Actor2", "Action"]
EVENT_GEOGRAPHY_FIELDS_TOTAL = {
    f"{entity}{field}": dtype
    for entity in EVENT_GEOGRAPHY_FIELDS_PREFIXES
    for field, dtype in EVENT_GEOGRAPHY_FIELDS.items()
}

DATA_MANAGEMENT_FIELDS = {
    "DATEADDED": "Int64",
    "SOURCEURL": str,
}

EVENT_FIELDS = (
    ID_AND_DATE_FIELDS
    | ACTOR_FIELDS_TOTAL
    | EVENT_ACTION_FIELDS
    | EVENT_GEOGRAPHY_FIELDS_TOTAL
    | DATA_MANAGEMENT_FIELDS
)


def parse_events(
    file_path: Path,
) -> pd.DataFrame:
    df = pd.read_csv(
        file_path,
        sep="\t",
        header=None,
        names=list(EVENT_FIELDS),
        dtype=EVENT_FIELDS,
    )
    return df


if __name__ == "__main__":
    events = parse_events(DATA_DIR / "20261129151500.export.CSV.zip")
    pd.set_option("display.max_rows", None)
    best_event = events.notna().sum(axis=1).argmax()
    print(pd.DataFrame({
        "value": events.loc[best_event],
        "dtype": events.dtypes,
    }))
