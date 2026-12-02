#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""CSV2HTML：総理大臣と徳川幕府の情報「CSV」からWebページ「HTML」を生成。"""
__author__ = 'AOKI Atsushi'
__version__ = '1.0.7'
__date__ = '2021/01/10 (Created: 2016/01/01)'

import os
import shutil
import urllib.request

from messaging import Condition, Interval
from primeministers.attributes import AttributesForPrimeMinisters
from primeministers.io import IO
from primeministers.reader import Reader

class Downloader(IO):
	"""ダウンローダ：CSVファイル・画像ファイル・サムネイル画像ファイルをダウンロードする。"""

	def __init__(self, input_table):
		"""ダウンローダのコンストラクタ。"""

		super().__init__(input_table)
		#OP変更 親クラスioでself.tableにinput_tableを保存するために追加処理を行わないようにする
		self._csv_filename = None

	def download_csv(self):
		"""情報を記したCSVファイルをダウンロードする。"""
	#OP変更 属性クラスから保存先ディレクトリとCSVのURLを取得し、urllib.request.urlretrieveで保存するよう変更
		class_attributes = self.attributes().__class__
		base_directory = class_attributes.base_directory()
		csv_url = class_attributes.csv_url()
		csv_filename = os.path.join(base_directory, os.path.basename(csv_url))
		urllib.request.urlretrieve(csv_url, csv_filename)
		self._csv_filename = csv_filename

	def download_images(self, image_filenames):
		"""画像ファイル群または縮小画像ファイル群をダウンロードする。"""
		#OP変更 for文の代わりにInterval.for_eachで要素を走査し、if文の代わりにCondition.if_trueで保存先フォルダ作成を行って画像をダウンロードするよう変更
		class_attributes = self.attributes().__class__
		base_directory = class_attributes.base_directory()
		base_url = class_attributes.base_url()

		def download_one(index):
			"""指定インデックスの画像ファイルを1件ダウンロードする。"""
			rel_path = image_filenames[index]
			dst_path = os.path.join(base_directory, rel_path)
			dst_dir = os.path.dirname(dst_path)
			Condition(lambda: dst_dir and not os.path.isdir(dst_dir)).if_true(
				lambda: os.makedirs(dst_dir, exist_ok=True)
			)
			src_url = base_url + rel_path
			urllib.request.urlretrieve(src_url, dst_path)

		Interval(0, lambda idx: idx < len(image_filenames), lambda idx: idx + 1).for_each(download_one)

	def perform(self):
		"""すべて（情報を記したCSVファイル・画像ファイル群・縮小画像ファイル群）をダウンロードする。"""
		def download_all():
		#OP変更 CSVダウンロード後、テーブルから取得した画像・サムネイルの各ファイル名をdownload_imagesへ渡すよう変更
			self.download_csv()
			a_reader = Reader(self.table())
			a_reader.perform()
			self.download_images(self.table().image_filenames())
			self.download_images(self.table().thumbnail_filenames())

		Condition(lambda: self.attributes().__class__ is AttributesForPrimeMinisters).if_true(download_all)
