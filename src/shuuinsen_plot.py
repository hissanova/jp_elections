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
        'western': datetime.date(1988 + 21, 8, 30),
        'japanese': 'H21'
    },
    46: {
        'western': datetime.date(1988 + 24, 12, 16),
        'japanese': 'H24'
    },
    47: {
        'western': datetime.date(1988 + 26, 12, 14),
        'japanese': 'H26'
    },
    48: {
        'western': datetime.date(1988 + 29, 10, 22),
        'japanese': 'H29'
    },
    49: {
        'western': datetime.date(2018 + 3, 10, 31),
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


def _get_normalizer(range_: Optional[Range]):
    if range_:
        max_, min_ = range_.max, range_.min

        def _normalizer(series):
            width = max_ - min_
            return (series - min_) / width
    else:
        max_, min_ = 0, 100

        def _normalizer(series):
            return series

    return max_, min_, _normalizer


def get_cmap(key):
    if key == "spectral":
        key = 'Spectral_r'

    _cmap = sns.color_palette(key, as_cmap=True)

    def _func(hue):
        return tuple(255 * v for v in _cmap(hue))

    return _cmap, _func


def _delete_space(string: str) -> str:
    return string.replace("\u3000", "")


@click.command()
@click.option('--cmap',
              'cmap_key',
              default="magma",
              type=click.Choice(['spectral', 'magma', 'mako']),
              help="colormap を指定します。")
@click.option('--normalizer',
              default='global',
              type=click.Choice(['global', 'each']),
              help="colormap 正規化のタイプを選びます")
def choropleth(cmap_key, normalizer):
    """ 衆院議員総選挙の都道府県別投票率を地図上にプロットします
    """
    cmap, cfunc = get_cmap(cmap_key)
    maxs = []
    mins = []
    for data in shuuinsen_stats:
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
        data["voting_rate"] = voting_rates_filtered
        rates = voting_rates_filtered["rate"]
        maxs.append(rates.max())
        mins.append(rates.min())

    # Plotting
    cm = 1 / 2.54  # centimeters in inches
    fig, axs = plt.subplots(2,
                            3,
                            figsize=(20 * cm, 20 * cm),
                            layout='constrained')
    fig.suptitle("衆院議員総選挙（比例） 都道府県別投票率", size=20)
    if normalizer == 'global':
        global_max = np.max(maxs)
        global_min = np.min(mins)
        # print(global_max, global_min)
        max_, min_, _normalizer = _get_normalizer(Range(
            global_min, global_max))
        # print(min_, max_, _normalizer)
        fig.colorbar(
            mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(min_, max_),
                                  cmap=cmap),
            ax=axs,
            orientation='horizontal',
            label='投票率',
            aspect=100,
        )
    axs = [a for axs_ in axs for a in axs_]
    for data, ax in zip_longest(shuuinsen_stats, axs):
        ax.set_axis_off()
        if data:
            nth_election = data["nth"]
            voting_rates_filtered = data["voting_rate"]
            rates = voting_rates_filtered["rate"]
            mean = 100 * rates.mean()
            if normalizer == 'each':
                max_, min_, _normalizer = _get_normalizer(
                    Range(max=rates.max(), min=rates.min()))
                fig.colorbar(
                    mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(
                        min_, max_),
                                          cmap=cmap),
                    ax=ax,
                    orientation='horizontal',
                    label='投票率',
                    aspect=5,
                    shrink=max_ - min_,
                )
            voting_rates_filtered = pd.concat(
                [voting_rates_filtered["pref"],
                 _normalizer(rates)],
                axis=1,
            )

            voting_heat_map = dict([x[0], cfunc(x[1])]
                                   for x in voting_rates_filtered.values)
            date = nth2date_dic[data['nth']]
            wes_date = date['western'].isoformat()  # type: ignore
            jap_year = date['japanese']

            title = f"第{nth_election}回:平均 {mean:.2f}%\n{wes_date}({jap_year})"
            ax.set_title(title, size=12)
            pct = picture(voting_heat_map)  # numpy.ndarray
            ax.imshow(pct)  # show graphics
    output_dir = Path("outputs/")
    plt.savefig(
        output_dir /
        f'election_map_{cmap_key}_{normalizer}_norm.png')  # save to PNG file


# nth_election = data["nth"]
# rates = voting_rates_filtered["rate"]
# mean = 100 * rates.mean()

# min_, max_, _normalizer = _get_normalizer((
#     rates.max(), rates.min()) if normalize else None)
# voting_rates_filtered = pd.concat(
#     [voting_rates_filtered["pref"],
#      _normalizer(rates)],
#     axis=1,
# )

# voting_heat_map = dict([x[0], cfunc(x[1])]
#                        for x in voting_rates_filtered.values)

# ax.set_axis_off()
# fig.colorbar(mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(min_, max_),
#                                    cmap=cmap),
#              ax=ax,
#              orientation='vertical',
#              label='投票率')

# title = f"第{nth_election}回衆院選 県別投票率\n平均投票率:{mean:.2f}%"
# plt.title(title, size=20)
# pct = picture(voting_heat_map)  # numpy.ndarray
# plt.imshow(pct)  # show graphics
# output_dir = Path("outputs/")
# plt.savefig(
#     output_dir /
#     f'{nth_election}th_election_map_{cmap_key}.png')  # save to PNG file

# # Initialize the matplotlib figure
# f, ax = plt.subplots(figsize=(4, 7.5))
# plt.grid(axis='x', color='0.80')

# voting_rates_filtered = pd.concat(
#     [voting_rates_filtered["pref"], 100 * rates],
#     axis=1,
# )

# voting_rates_filtered = voting_rates_filtered.sort_values("rate",
#                                                           ascending=False)
# # Plot the total crashes
# sns.set_color_codes("pastel")
# sns.barplot(
#     x="rate",
#     y="pref",
#     data=voting_rates_filtered,
# )

# # Add a legend and informative axis label
# ax.set(xlim=(0, voting_rates_filtered["rate"].iloc[0]),
#        ylabel="都道府県",
#        xlabel="投票率(%)")
# sns.despine(left=True, bottom=True)
# plt.title(title, size=20)
# plt.savefig(
#     output_dir /
#     f'{nth_election}th_election_rate_ranking.png')  # save to PNG file


@click.group()
def cli():
    """
    """
    pass


cli.add_command(choropleth)

if __name__ == '__main__':
    cli()
