# from urllib.request import urlopen
import json

import pandas as pd
from geojson_rewind import rewind
import plotly.express as px

with open('./outputs/shuuinsen_stats.json') as fp:
    shuuinsen_stats = json.load(fp)

df = pd.DataFrame.from_dict(shuuinsen_stats[0]["voting_rate"])

# https://github.com/smartnews-smri/japan-topography?tab=readme-ov-file から。
with open('./resources/prefectures.json') as fp:
    districts = json.load(fp)
districts = rewind(districts, rfc7946=False)

fig = px.choropleth(
    df,
    geojson=districts,
    color="rate",
    locations="pref",
    featureidkey="properties.N03_001",
    projection="mercator",
)

fig.update_geos(fitbounds="locations", visible=False)
fig.update_layout(margin={"r": 1, "t": 0, "l": 0, "b": 0})
fig.show()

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
