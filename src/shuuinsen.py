import argparse
from pathlib import Path
import json
from urllib.request import urlretrieve
import os
import re

import pandas as pd
from japanmap import picture
import matplotlib.pyplot as plt
import matplotlib as mpl
import seaborn as sns
# import するだけで matplotlib で日本語がプロットできるようになる
import japanize_matplotlib  # noqa F401

shuuinsen_voter_stats_key = "都道府県別有権者数、投票者数（比例代表）"

shuuinsen_stats = {}

with open("./outputs/shuingiin_xls.json", 'r') as json_path:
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
            data["nth"] = re.findall(r'第(\d\d)回', election)[0]
            shuuinsen_stats["/".join([election,
                                      shuuinsen_voter_stats_key])] = data
print(shuuinsen_stats)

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


def get_cmap(key):
    if key == "spectral":
        key = 'Spectral_r'

    _cmap = sns.color_palette(key, as_cmap=True)

    def _func(hue):
        return tuple(255 * v for v in _cmap(hue))

    return _cmap, _func


def _delete_space(string: str) -> str:
    return string.replace("\u3000", "")


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cmap',
                        default="magma",
                        choices=['spectral', 'magma', 'mako'],
                        help="colormap を指定します。")
    parser.add_argument('--dont_normalize',
                        action='store_true',
                        help="colormap を正規化したくない時に指定します")
    return parser.parse_args()


args = parse_args()
cmap_key = args.cmap
normalize = not args.dont_normalize

for election, data in shuuinsen_stats.items():
    shuuinsen_voter_stat = data["path"]
    nth_election = data["nth"]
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

    cmap, cfunc = get_cmap(cmap_key)

    # voting_rates_filtered = filter(lambda x: "計" not in x[0],voting_rates.values)
    voting_rates_filtered = voting_rates.loc[
        lambda df: df["pref"].apply(lambda x: x.count("計") == 0), :]

    rates = voting_rates_filtered["rate"]
    mean = 100 * rates.mean()

    if normalize:
        max_, min_ = rates.max(), rates.min()

        def _normalizer(series):
            width = max_ - min_
            return (series - min_) / width
    else:
        max_, min_ = 0, 100

        def _normalizer(series):
            return series

    voting_rates_filtered = pd.concat(
        [voting_rates_filtered["pref"],
         _normalizer(rates)],
        axis=1,
    )

    voting_heat_map = dict([x[0], cfunc(x[1])]
                           for x in voting_rates_filtered.values)

    fig, ax = plt.subplots(layout='constrained')

    ax.set_axis_off()
    fig.colorbar(mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(min_, max_),
                                       cmap=cmap),
                 ax=ax,
                 orientation='vertical',
                 label='投票率')

    plt.title(f"第{nth_election}回衆院選 県別投票率\n平均投票率:{mean:.2f}%", size=20)
    pct = picture(voting_heat_map)  # numpy.ndarray
    plt.imshow(pct)  # show graphics
    output_dir = Path("outputs/")
    plt.savefig(
        output_dir /
        f'{nth_election}th_election_map_{cmap_key}.png')  # save to PNG file

    # sns.set_theme(style="whitegrid")

    # Initialize the matplotlib figure
    f, ax = plt.subplots(figsize=(4, 7.5))
    plt.grid(axis='x', color='0.80')

    voting_rates_filtered = pd.concat(
        [voting_rates_filtered["pref"], 100 * rates],
        axis=1,
    )

    voting_rates_filtered = voting_rates_filtered.sort_values("rate",
                                                              ascending=False)
    # Plot the total crashes
    sns.set_color_codes("pastel")
    sns.barplot(
        x="rate",
        y="pref",
        data=voting_rates_filtered,
    )

    # Add a legend and informative axis label
    ax.set(xlim=(0, voting_rates_filtered["rate"].iloc[0]),
           ylabel="都道府県",
           xlabel="投票率(%)")
    sns.despine(left=True, bottom=True)
    plt.title(f"第{nth_election}回衆院選 県別投票率\n平均投票率:{mean:.2f}%", size=20)
    plt.savefig(
        output_dir /
        f'{nth_election}th_election_rate_ranking.png')  # save to PNG file
