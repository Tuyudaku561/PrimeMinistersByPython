#!/usr/bin/env python
# -*- coding: utf-8 -*-
from messaging import Condition, Interval
"""CSV2HTML：総理大臣と徳川幕府の情報「CSV」からWebページ「HTML」を生成。"""
__author__ = 'AOKI Atsushi'
__version__ = '1.0.7'
__date__ = '2021/01/10 (Created: 2016/01/01)'

class Table:
	"""表：情報テーブル。"""

	def __init__(self, kind_string, class_attributes):
		"""テーブルのコンストラクタ。"""

		super().__init__()
		self._attributes = class_attributes(kind_string)
		self._tuples = []

	def __str__(self):
		"""自分自身を文字列にして、それを応答する。"""

		parts = ['0: ' + str(self.attributes())]

		def append_tuple(index):
			parts.append('\n' + str(index + 1) + ': ' + str(self._tuples[index]))

		Interval(0, lambda index: index < len(self._tuples), lambda index: index + 1).for_each(
			append_tuple
		)

		return "".join(parts)

	def add(self, a_tuple):
		"""タプルを追加する。"""

		self._tuples.append(a_tuple)

	def attributes(self):
		"""属性リストを応答する。"""

		return self._attributes

	def _filenames_for_key(self, filename_key):
		"""指定キーに対応する、空でないファイル名群を応答する。"""

		keys = self._attributes.keys()
		filenames = []

		def collect_filenames():
			index = keys.index(filename_key)

			def append_filename(tuple_index):
				value = self._tuples[tuple_index].values()[index]
				Condition(lambda: value is not None).if_true(
					lambda: filenames.append(value)
				)

			Interval(
				0,
				lambda tuple_index: tuple_index < len(self._tuples),
				lambda tuple_index: tuple_index + 1,
			).for_each(append_filename)

		Condition(lambda: filename_key in keys).if_true(collect_filenames)

		return filenames

	def image_filenames(self):#機能を実装11/15
		"""画像ファイル群をリストにして応答する。"""

		return self._filenames_for_key("image")
		#(lambda x: x)(self) # NOP

	def thumbnail_filenames(self):#image_filenamesと同じ方法を採用11/15
		"""縮小画像ファイル群をリストにして応答する。"""

		return self._filenames_for_key("thumbnail")
		#return (lambda x: x)(self) # answer something


	def tuples(self):
		"""タプル群を応答する。"""

		return self._tuples
