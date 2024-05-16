# from urllib.request import urlopen
import json
from datetime import datetime

import pandas as pd
from geojson_rewind import rewind
import plotly.express as px
import plotly.graph_objects as go
from plotly.offline import plot

with open('./outputs/shuuinsen_stats.json') as fp:
    shuuinsen_stats = json.load(fp)
# https://github.com/smartnews-smri/japan-topography?tab=readme-ov-file から。
with open('./resources/prefectures.json') as fp:
    districts = json.load(fp)
districts = rewind(districts, rfc7946=False)

election_stats = shuuinsen_stats[0]
rate = election_stats["voting_rate"]
df = pd.DataFrame.from_dict(rate)
df['rate'] = df['rate'].apply(lambda x: round(100 * x, 2))
df['投票率'] = df['rate'].apply(lambda x: f"{x}%")

fig = px.choropleth(
    df,
    geojson=districts,
    color="rate",
    locations="pref",
    featureidkey="properties.N03_001",
    projection="mercator",
    labels={'rate': '投票率(%)'},
    hover_name="pref",
    hover_data={
        "投票率": True,
        "pref": False,
        "rate": False
    },
)

date = datetime.fromisoformat(election_stats['date']['western'])
date_str = f"{date.year}年({election_stats['date']['japanese']}){date.month}月{date.day}日 執行"

fig.update_layout(
    title_text=f"第{election_stats['nth']}回衆議院議員総選挙 都道府県別投票率<br>" + date_str,
    margin={
        "r": 0,
        "t": 50,
        "l": 0,
        "b": 0
    },
)
fig.update_geos(fitbounds="locations", visible=False)

embed_string = plot(fig, output_type='div', include_plotlyjs='cdn')
with open("outputs/test_plotly.html", 'w') as fp:
    fp.write(embed_string)

# traces = []
# for election_stats in shuuinsen_stats[:2]:
#     rate = election_stats["voting_rate"]
#     df = pd.DataFrame.from_dict(rate)
#     df['rate'] = df['rate'].apply(lambda x: round(100 * x, 2))
#     df['投票率'] = df['rate'].apply(lambda x: f"{x}%")

#     traces.append(
#         go.Choropleth(
#             geojson=districts,
#             z=df["rate"],
#             locations=df["pref"],
#             featureidkey="properties.N03_001",
#             # projection="mercator",
#             # labels={'rate': '投票率(%)'},
#             # hover_name="pref",
#             # hover_data={
#             #     "投票率": True,
#             #     "pref": False,
#             #     "rate": False
#             # },
#         ))

#     date = datetime.fromisoformat(election_stats['date']['western'])
#     date_str = f"{date.year}年({election_stats['date']['japanese']}){date.month}月{date.day}日 執行"

# layout = go.Layout(
#     title_text=f"第{election_stats['nth']}回衆議院議員総選挙 都道府県別投票率<br>" + date_str,
#     margin={
#         "r": 0,
#         "t": 50,
#         "l": 0,
#         "b": 0
#     },
# )

# fig = go.Figure(traces, layout=layout)
# fig.update_geos(fitbounds="locations", visible=False)

# fig.show()

# with urlopen(
#         'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json'
# ) as response:
#     counties = json.load(response)

# df = pd.read_csv(
#     "https://raw.githubusercontent.com/plotly/datasets/master/fips-unemp-16.csv",
#     dtype={"fips": str})

# fig = px.choropleth(
#     df,
#     geojson=districts,
#     locations='fips',
#     color='unemp',
#     color_continuous_scale="Viridis",
#     range_color=(0, 12),
#     scope="asia",
#     # labels={'unemp': 'unemployment rate'},
# )
