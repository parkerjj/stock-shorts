"""每条视频发出去时配的标题和文字。POSTS[语言][栏目] = (标题, 正文, 标签)"""
POSTS = {
 'en': {'day': ('Apple jumped 33% in one day. Its biggest rival paid for it.',
  'August 6, 1997. Microsoft puts $150 million into Apple, the crowd boos, and the stock jumps 33%.\nWould you have bought it that day?',
  ['Apple', 'Microsoft', 'StockMarket'])},
 'ja': {'day': ('Appleが1日で33%上昇。お金を出したのは宿敵Microsoft',
  '1997年8月6日、MicrosoftがAppleに1億5000万ドルを出資。会場はブーイング、株価は1日で33%上昇しました。\nあなたなら、あの日、買えましたか？',
  ['Apple', 'Microsoft', '米国株'])},
 'zh-TW': {'day': ('蘋果一天漲 33%，出錢的竟然是死對頭微軟',
  '1997 年 8 月 6 日，微軟拿出 1.5 億美元投資蘋果，現場一片噓聲，股價一天漲了 33%。\n如果是你，那天敢買嗎？',
  ['蘋果', '微軟', '美股'])},
}
NOTE = {'en': 'Not investment advice. AI voice.', 'ja': '投資助言ではありません。音声はAIです。', 'zh-TW': '非投資建議，旁白由 AI 配音。'}
