# 日本の選挙投票率の地図上での可視化

## 概要

このプロジェクトでは、日本の選挙に関する投票率データを用いて、地域ごとの投票率の違いを地図上に可視化しました。

Pythonによるデータ整形と、GeoPandasを用いた地理空間データ処理を行い、地域単位で投票率の分布を確認できるようにしています。
(現在、都道府県別のみ実装。)

## 目的

- 投票率の地域差を可視化する
- 選挙データと行政区域データを結合し、地図上に表現する
- GeoPandasを用いた地理空間データ処理の実践

## 使用データ

- 選挙投票率データ: 総務省データ
  https://www.soumu.go.jp/senkyo/senkyo_s/data/
  - 第45回〜49回までの衆議院総選挙
- 国土数値情報：行政区域データ  
  https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-v2_4.html

## 使用技術

- Python
- pandas
- GeoPandas
- matplotlib
- plotly
- Jupyter Notebook

## 分析・可視化の流れ

1. 投票率データの読み込み
2. 行政区域データの読み込み
3. 地域名・コードを用いたデータ結合
4. 欠損値や表記ゆれの確認
5. GeoPandasによる地図データ処理
6. 投票率を地図上に可視化(ヒートマップ)

## 可視化例

<!-- ここに outputs フォルダ内の画像を貼る -->

![各県投票率のヒートマップ(各年最大・最小値で正規化)](outputs/election_map_magma_each_norm.png)
![各県投票率のヒートマップ(通年最大・最小値で正規化)](outputs/election_map_magma_each_norm.png)

## このプロジェクトで工夫した点

- 表形式データと地理空間データを結合し、地図上で可視化した
- 地域ごとの差が直感的に分かるよう、色分けによる可視化を行った
- 再利用しやすいように、データ処理と可視化の流れを整理した

## 実行方法

```bash
poetry install
poetry run jupyter notebook
```
