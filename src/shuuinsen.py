import argparse
from colorsys import hsv_to_rgb

import pandas as pd
from japanmap import picture
import matplotlib.pyplot as plt
import matplotlib as mpl
import japanize_matplotlib
import seaborn as sns

shuuinsen_stats = "./resources/general_elections/000776965.xls"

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
# print(index)


def get_cmap(key):
    if key == "spectral":
        key = "Spectral"
    _cmap = sns.color_palette(key, as_cmap=True)

    def _func(hue):
        return tuple(255 * v for v in _cmap(hue))

    return _cmap, _func


def _delete_space(string: str) -> str:
    return string.replace("\u3000", "")


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cmap',
                        default="spectral",
                        choices=['spectral', 'magma', 'mako'],
                        help="")
    return parser.parse_args()


args = parse_args()
cmap_key = args.cmap
with open(shuuinsen_stats, 'rb') as fp:
    df = pd.read_excel(fp, names=index)

df = df[4:]

df = df.apply(lambda x: _delete_space(x) if type(x) is str else x)
voting_rates = df.apply(lambda x: pd.Series(
    [_delete_space(x.iloc[1]), x.iloc[7] / x.iloc[4]], index=['pref', 'rate']),
                        axis=1)

cmap, cfunc = get_cmap(cmap_key)

# voting_rates_filtered = filter(lambda x: "計" not in x[0], voting_rates.values)
voting_rates_filtered = voting_rates.loc[
    lambda df: df["pref"].apply(lambda x: x.count("計") == 0), :]


def normalize(ser, max_, min_):
    width = max_ - min_
    return (ser - min_) / width


rates = voting_rates_filtered["rate"]
max_, min_ = rates.max(), rates.min()
mean = 100 * rates.mean()

voting_rates_filtered = pd.concat(
    [voting_rates_filtered["pref"],
     normalize(rates, max_, min_)], axis=1)

voting_heat_map = dict(
    map(lambda x: [x[0], cfunc(x[1])], voting_rates_filtered.values))

fig, ax = plt.subplots(layout='constrained')

ax.set_axis_off()
fig.colorbar(mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(min_, max_),
                                   cmap=cmap),
             ax=ax,
             orientation='vertical',
             label='投票率')

nth_election = 0
plt.title(f"第{nth_election}回衆院選 県別投票率\n平均投票率:{mean:.2f}%", size=20)
pct = picture(voting_heat_map)  # numpy.ndarray
plt.imshow(pct)  # show graphics
plt.savefig(f'{nth_election}th_election_map.png')  # save to PNG file
