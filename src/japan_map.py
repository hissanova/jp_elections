# import geopandas as gpd
import matplotlib.pyplot as plt
from japanmap import picture, get_data, pref_map

pct = picture({'北海道': 'blue', '沖縄県': 'red'})  # numpy.ndarray
# pct = picture({1: 'blue'})  # same to above
plt.imshow(pct)  # show graphics
plt.savefig('map.png')  # save to PNG file
# svg = pref_map(range(1, 48), qpqo=get_data())  # IPython.display.SVG
# print(svg.data)  # SVG source

# filename = "resources/N03-200101_GML/N03-20_200101.shp"
# japan = gpd.read_file(filename, encoding="cp932")
# print(japan.head(5))

# japan.plot(edgecolor='gray', facecolor='none')
# # グラフのタイトルを設定する
# plt.title('Japan Map')

# # 軸を非表示にする
# plt.axis('off')

# # 地図を表示する
# plt.show()
