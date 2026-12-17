#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""CSV2HTML：総理大臣と徳川幕府の情報「CSV」からWebページ「HTML」を生成。"""
__author__ = 'AOKI Atsushi'
__version__ = '1.0.7'
__date__ = '2021/01/10 (Created: 2016/01/01)'

import datetime  # 変更: 在位日数計算のために有効化
import os
import os.path
import re  # 変更: 在位期間文字列から年月日を抽出するために有効化
import subprocess

from messaging import Condition, Interval, ValueHolder  # 変更: 制御構文の代替としてインポート
from primeministers.downloader import Downloader
from primeministers.table import Table
from primeministers.tuple import Tuple  # 変更: 出力用レコード生成のために有効化
from primeministers.writer import Writer

# pylint: disable=R0201
# R0201: Method could be a function (no-self-use)

class Translator:
	"""トランスレータ：CSVファイルをHTMLページへと変換するプログラム。"""

	def __init__(self, classOfAttributes):
		"""トランスレータのコンストラクタ。"""

		super().__init__()
		classOfAttributes.flush_base_directory()
		self._input_table = Table('input', classOfAttributes)
		self._output_table = Table('output', classOfAttributes)

	def compute_string_of_days(self, period):
		"""在位日数を計算して、それを文字列にして応答する。"""

		# 変更:「YYYY年M月D日〜YYYY年M月D日」から在位日数を計算
		parts = period.split('〜')
		start_nums = re.findall(r'\d+', parts[0])
		start_date = datetime.date(int(start_nums[0]), int(start_nums[1]), int(start_nums[2]))

		end_holder = ValueHolder(datetime.date.today())
		end_string_holder = ValueHolder('')
		Condition(lambda: len(parts) > 1).if_true(
			lambda: end_string_holder.set(parts[1].strip())
		)
		end_str = end_string_holder.get()
		end_nums = re.findall(r'\d+', end_str)
		Condition(lambda: len(end_nums) >= 3).if_true(
			lambda: end_holder.set(datetime.date(int(end_nums[0]), int(end_nums[1]), int(end_nums[2])))
		)

		days = (end_holder.get() - start_date).days + 1
		return str(days)

	def compute_string_of_image(self, a_tuple):
		"""サムネイル画像から画像へ飛ぶためのHTML文字列を作成して、それを応答する。"""

		# 変更: サムネイル画像から元画像へリンクするHTMLタグを生成
		input_keys = a_tuple.attributes().keys()
		values = a_tuple.values()
		image_file = values[input_keys.index('image')]
		thumbnail_file = values[input_keys.index('thumbnail')]

		base_directory = a_tuple.attributes().__class__.base_directory()
		thumbnail_path = os.path.join(base_directory, thumbnail_file)
		image_info = subprocess.check_output(
			['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', thumbnail_path],
			text=True,
		)
		width, height = map(int, re.findall(r'pixel(?:Width|Height):\s*(\d+)', image_info))

		alt_name = os.path.basename(thumbnail_file)
		return (
			f'<a href="{image_file}">'
			f'<img class="borderless" src="{thumbnail_file}" width="{width}" height="{height}" alt="{alt_name}">'
			f'</a>'
		)

	def execute(self):
		"""CSVファイルをHTMLページへと変換する。"""

		# ダウンローダに必要なファイル群をすべてダウンロードしてもらい、
		# 入力となるテーブルを獲得する。
		a_downloader = Downloader(self._input_table)
		a_downloader.perform()

		# トランスレータに入力となるテーブルを渡して変換してもらい、
		# 出力となるテーブルを獲得する。
		print(self._input_table)
		self.translate()
		print(self._output_table)

		# ライタに出力となるテーブルを渡して、
		# Webページを作成してもらう。
		a_writer = Writer(self._output_table)
		a_writer.perform()

		# 作成したページをウェブブラウザで閲覧する。
		class_attributes = self._output_table.attributes().__class__
		base_directory = class_attributes.base_directory()
		index_html = class_attributes.index_html()
		a_command = "open -a 'Safari' " + base_directory + os.sep + index_html
		subprocess.getoutput(a_command)

	@classmethod
	def perform(cls, class_attributes):
		"""属性リストのクラスを受け取り、CSVファイルをHTMLページへと変換する。"""

		# トランスレータのインスタンスを生成する。
		a_translator = cls(class_attributes)
		# トランスレータにCSVファイルをHTMLページへ変換するように依頼する。
		a_translator.execute()

	def translate(self):
		"""CSVファイルを基にしたテーブルから、HTMLページを基にするテーブルに変換する。"""

		# 変更 OP: 入力テーブルの属性名とタプル群を出力テーブル形式へ変換して格納
		input_keys = self._input_table.attributes().keys()
		input_names = self._input_table.attributes().names()
		output_attributes = self._output_table.attributes()
		output_keys = output_attributes.keys()
		output_names = output_attributes.names()

		#出力用の見出し行を構築
		def set_output_name(col_index):
			key = output_keys[col_index]
			Condition(lambda: key == 'days').if_then_else(
				lambda: output_names.__setitem__(col_index, '在位日数'),
				lambda: output_names.__setitem__(col_index, input_names[input_keys.index(key)]),
			)

		Interval(0, lambda idx: idx < len(output_keys), lambda idx: idx + 1).for_each(set_output_name)

		#各レコードTupleを出力用の列構成に変換
		input_tuples = self._input_table.tuples()

		def translate_tuple(row_index):
			in_tuple = input_tuples[row_index]
			in_values = in_tuple.values()
			out_values = []

			def append_col_value(col_index):
				key = output_keys[col_index]
				val_holder = ValueHolder('')
				Condition(lambda: key == 'days').if_then_else(
					lambda: val_holder.set(self.compute_string_of_days(in_values[input_keys.index('period')])),
					lambda: Condition(lambda: key == 'image').if_then_else(
						lambda: val_holder.set(self.compute_string_of_image(in_tuple)),
						lambda: val_holder.set(in_values[input_keys.index(key)]),
					),
				)
				out_values.append(val_holder.get())

			Interval(0, lambda idx: idx < len(output_keys), lambda idx: idx + 1).for_each(append_col_value)
			self._output_table.add(Tuple(output_attributes, out_values))

		Interval(0, lambda idx: idx < len(input_tuples), lambda idx: idx + 1).for_each(translate_tuple)