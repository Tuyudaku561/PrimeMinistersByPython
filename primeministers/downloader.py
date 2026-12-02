#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""CSV2HTML：総理大臣と徳川幕府の情報「CSV」からWebページ「HTML」を生成。"""
__author__ = 'AOKI Atsushi'
__version__ = '1.0.7'
__date__ = '2021/01/10 (Created: 2016/01/01)'

import os
# import shutil
import urllib.request

from messaging import Condition, Interval
from primeministers.io import IO

from primeministers.reader import Reader  

class Downloader(IO):
	"""ダウンローダ：CSVファイル・画像ファイル・サムネイル画像ファイルをダウンロードする。"""

	def __init__(self, input_table):
		"""ダウンローダのコンストラクタ。"""

		super().__init__(input_table)
		# 変更(#NOP): 親クラスIOのコンストラクタでself._tableにinput_tableが設定されるため追加処理は行わない
		self._csv_filename = None

	def download_csv(self):
		"""情報を記したCSVファイルをダウンロードする。"""

		# 変更(#NOP): 属性クラスから保存先ディレクトリとCSVのURLを取得し、ローカルにダウンロード保存するよう実装
		class_attributes = self.attributes().__class__
		base_directory = class_attributes.base_directory()
		csv_url = class_attributes.csv_url()
		csv_filename = os.path.join(base_directory, os.path.basename(csv_url))
		urllib.request.urlretrieve(csv_url, csv_filename)
		self._csv_filename = csv_filename

	def download_images(self, image_filenames):
		"""画像ファイル群または縮小画像ファイル群をダウンロードする。"""

		# 変更(#NOP): for文の代わりにInterval.for_each、if文の代わりにCondition.if_trueを用いて画像を順次ダウンロードするよう実装
		class_attributes = self.attributes().__class__
		base_directory = class_attributes.base_directory()
		base_url = class_attributes.base_url()

		def download_one(index):
			"""指定インデックスの画像ファイルを1件ダウンロードする。"""

			rel_path = image_filenames[index]
			dst_path = os.path.join(base_directory, rel_path)
			dst_dir = os.path.dirname(dst_path)
			Condition(lambda: bool(dst_dir) and not os.path.isdir(dst_dir)).if_true(
				lambda: os.makedirs(dst_dir, exist_ok=True)
			)
			src_url = base_url + rel_path
			urllib.request.urlretrieve(src_url, dst_path)

		Interval(0, lambda index: index < len(image_filenames), lambda index: index + 1).for_each(download_one)

	def perform(self):
		"""すべて（情報を記したCSVファイル・画像ファイル群・縮小画像ファイル群）をダウンロードする。"""

		# 変更(#NOP): CSVダウンロード後にReaderでCSVをテーブルへ読み込み、取得した画像・縮小画像リストをダウンロードするよう実装
		self.download_csv()
		a_reader = Reader(self.table(),self._csv_filename)
		a_reader.perform()
		self.download_images(self.table().image_filenames())
		self.download_images(self.table().thumbnail_filenames())