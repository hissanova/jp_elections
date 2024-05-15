from pathlib import Path
import json
from urllib.request import urlretrieve
import os
import re
from typing import NamedTuple, Tuple, Optional
from itertools import zip_longest
import datetime

import pandas as pd
from japanmap import picture
import matplotlib.pyplot as plt
import matplotlib as mpl
import seaborn as sns
import numpy as np
# import するだけで matplotlib で日本語がプロットできるようになる
import japanize_matplotlib  # noqa F401
import click


class Range(NamedTuple):
    min: float
    max: float


shuuinsen_voter_stats_key = "都道府県別有権者数、投票者数（比例代表）"

shuuinsen_stats = []

with open("./resources/general_elections/shuingiin_xls.json",
          'r') as json_path:
    shugiin_xls_map = json.load(json_path)
    shugiin_xls_map = shugiin_xls_map["衆議院議員総選挙・最高裁判所裁判官国民審査結果調"]
    shugiin_xls_map = shugiin_xls_map["衆議院議員総選挙・最高裁判所裁判官国民審査　結果調"]
    shugiin_xls_map.pop("xls_list")
    # print(shugiin_xls_map.keys())
    for election, xls_map in shugiin_xls_map.items():
        # print(election)
        # print(xls_map.keys())
        xls_list = xls_map["xls_list"]
        shuuinsen_voter_stats = None
        for key in xls_list.keys():
            # print(shuuinsen_voter_stats_key in key, key)
            if shuuinsen_voter_stats_key in key:
                shuuinsen_voter_stats = xls_list.get(key)
        # print(shuuinsen_voter_stats)
        if shuuinsen_voter_stats:
            filename = shuuinsen_voter_stats.split("/")[-1]
            target_path = f"./resources/general_elections/{filename}"
            if not os.path.exists(target_path):
                print(f"Downlaoding: {filename}...")
                urlretrieve(shuuinsen_voter_stats, target_path)
            data = {}
            data["url"] = shuuinsen_voter_stats
            data["path"] = target_path
            data["nth"] = int(re.findall(r'第(\d\d)回', election)[0])
            # data["date"] = tuple(
            #     int(s) for s in re.findall(r'(\d?\d)\.(\d?\d)\.(\d?\d)執行',
            #                                election)[0])
            data["election"] = "/".join([election, shuuinsen_voter_stats_key])
            shuuinsen_stats.append(data)
shuuinsen_stats = sorted(shuuinsen_stats, key=lambda d: d["nth"])
# print(shuuinsen_stats)
# print({d['nth']: d['date'] for d in shuuinsen_stats})

nth2date_dic = {
    45: {
        'western': datetime.date(1988 + 21, 8, 30).isoformat(),
        'japanese': 'H21'
    },
    46: {
        'western': datetime.date(1988 + 24, 12, 16).isoformat(),
        'japanese': 'H24'
    },
    47: {
        'western': datetime.date(1988 + 26, 12, 14).isoformat(),
        'japanese': 'H26'
    },
    48: {
        'western': datetime.date(1988 + 29, 10, 22).isoformat(),
        'japanese': 'H29'
    },
    49: {
        'western': datetime.date(2018 + 3, 10, 31).isoformat(),
        'japanese': 'R3'
    },
}

header = [
    [
        "地方",
        "都道府県",
        "有権者",
        "有権者",
        "有権者",
        "投票者",
        "投票者",
        "投票者",
        "棄権者",
        "棄権者",
        "棄権者",
    ],
    [
        "地方",
        "都道府県",
        "男",
        "女",
        "計",
        "男",
        "女",
        "計",
        "男",
        "女",
        "計",
    ],
]

tuples = list(zip(*header))

index = pd.MultiIndex.from_tuples(tuples)


def _delete_space(string: str) -> str:
    return string.replace("\u3000", "")


for data in shuuinsen_stats:
    data['date'] = nth2date_dic[data['nth']]
    shuuinsen_voter_stat = data["path"]
    with open(shuuinsen_voter_stat, 'rb') as fp:
        df = pd.read_excel(fp, names=index)

    df = df[4:]

    df = df.apply(lambda x: _delete_space(x) if type(x) is str else x)

    voting_rates = df.apply(
        lambda x: pd.Series(
            [_delete_space(x.iloc[1]), x.iloc[7] / x.iloc[4]],
            index=['pref', 'rate'],
        ),
        axis=1,
    )

    # voting_rates_filtered = filter(lambda x: "計" not in x[0],voting_rates.values)
    voting_rates_filtered = voting_rates.loc[
        lambda df: df["pref"].apply(lambda x: x.count("計") == 0), :]
    data["voting_rate"] = voting_rates_filtered.\
        set_index(pd.Index(list(range(1, 48)))).\
        to_dict()

with open("./outputs/shuuinsen_stats.json", 'w') as fp:  # type: ignore
    json.dump(
        shuuinsen_stats,
        fp,  # type: ignore
        ensure_ascii=False,
        indent=2,
    )
