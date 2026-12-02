#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""CSV2HTML：総理大臣と徳川幕府の情報「CSV」からWebページ「HTML」を生成。"""
__author__ = 'AOKI Atsushi'
__version__ = '1.0.7'
__date__ = '2021/01/10 (Created: 2016/01/01)'

# import os

from primeministers.io import IO
from primeministers.tuple import Tuple
from messaging import  Interval

class Reader(IO):
	"""リーダ：情報を記したCSVファイルを読み込んでテーブルに仕立て上げる。"""

	def __init__(self, input_table, filename):
		"""リーダのコンストラクタ。"""

		super().__init__(input_table)
		self._filename = filename

	def perform(self):
		"""ダウンロードしたCSVファイルを読み込む。"""
		csv_list = self.read_csv(self._filename)

		# 1行目（インデックス0）を属性名（ヘッダ）としてテーブルのAttributesに設定
		attributes = self.table().attributes()
		attributes.names()[:] = csv_list[0]

		# 2行目以降（インデックス1以降）を1行ずつTupleにしてテーブルに追加
		def add_tuple(row_index):
			a_tuple = Tuple(attributes, csv_list[row_index])
			self.table().add(a_tuple)

		Interval(1, lambda row_index: row_index < len(csv_list), lambda row_index: row_index + 1).for_each(add_tuple)
		
