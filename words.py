"""三种语言的旁白、画面文字和声音。LINES 每句：编号、字幕、送去配音的文字（| 是换行）"""
import json
# 每个栏目固定一个声音；同一天不同栏目，声音自然就不一样
CAST = {'zh-TW': {'answer': 'twf', 'day': 'twm'}, 'en': {'answer': 'aiden', 'day': 'ryan'}, 'ja': {'answer': 'ono', 'day': 'jam'}}
# clone：模仿 assets/voices 里的声音特征；speaker：模型自带的声音。网址单独录好，在 assets/voices/*.brand.wav
VOICES = {
    'twf': dict(lang='zh-TW', clone=True),
    'twm': dict(lang='zh-TW', clone=True),
    'aiden': dict(lang='en', speaker='aiden'),
    'ryan': dict(lang='en', speaker='ryan'),
    'ono': dict(lang='ja', speaker='ono_anna', tempo=1.1),
    'jam': dict(lang='ja', clone=True),
}
# 日语：模型会把「下がる」念成「したがる」，直接给假名
JREAD={"下がる":"さがる","AI":"エーアイ","19.75":"じゅうきゅうてんななご","26.31":"にじゅうろくてんさんいち"}
def jread(t):
    for a,b in JREAD.items(): t=t.replace(a,b)
    return t
LINES = {'zh-TW': json.load(open('lines.zh-TW.json')), 'en': {
 'answer': [
  ['a1', 'Yesterday, AI said NVIDIA|goes up. Did it?', 'Yesterday, AI said NVIDIA goes up. Did it?'],
  ['a2', 'Up 3% by 2 p.m.,|and still climbing.', 'Up 3 percent by 2 PM, and still climbing.'],
  ['a3', 'It closed up 4.4%.|AI got it right.', 'It closed up 4.4 percent. AI got it right.'],
  ['b1', 'Airbnb? AI said down.', 'Airbnb? AI said down.'],
  ['b2', 'Down 0.5%. Right again.', 'Down 0.5 percent. Right again.'],
  ['c1', 'AMD? AI said down, too.', 'AMD? AI said down, too.'],
  ['c2', 'But it rose 2.5%.|AI got it wrong.', 'But it rose 2.5 percent. AI got it wrong.'],
  ['d1', 'NVIDIA tomorrow: up or down?|Leave your guess below.', 'NVIDIA tomorrow: up, or down? Leave your guess below.'],
  ['d2', "See tomorrow's forecasts at", "See tomorrow's forecasts at:"]],
 'day': [
  ['a1', 'August 6, 1997.|Apple jumps 33% in one day.', 'August 6th, 1997. Apple jumps 33 percent in one day.'],
  ['b1', 'Its biggest rival, Microsoft,|puts $150 million into Apple.', 'Its biggest rival, Microsoft, puts 150 million dollars into Apple.'],
  ['b2', 'Bill Gates appears on a giant|screen. The crowd boos.', 'Bill Gates appears on a giant screen. The crowd boos.'],
  ['c1', 'The stock still leaps, from|under $20 to over $26.', 'The stock still leaps, from under 20 dollars, to over 26.'],
  ['d1', 'Today, Apple trades at|1,471 times that price.', 'Today, Apple trades at one thousand, four hundred and seventy-one times that price.'],
  ['e1', 'Would you have bought it|that day?', 'Would you have bought it that day?'],
  ['e2', 'What does AI say about|stocks today? Find out at', 'What does AI say about stocks today? Find out at:']]},
 'ja': {
 'answer': [
  ['a1', 'AIは昨日、NVIDIAは|上がると予想。結果は？', 'AIは昨日、エヌビディアは上がると予想。結果は？'],
  ['a2', '午後2時には3%上昇。|ぐんぐん上がります。', '午後2時には、3パーセント上昇。ぐんぐん上がります。'],
  ['a3', '最後は4.4%上昇。|正解です。', '最後は、4.4パーセント上昇。正解です。'],
  ['b1', 'Airbnbは、下がると予想。', 'エアビーアンドビーは、下がると予想。'],
  ['b2', '0.5%下げて、これも正解。', '0.5パーセント下げて、これも正解。'],
  ['c1', 'AMDも、下がると予想。', 'エーエムディーも、下がると予想。'],
  ['c2', 'ところが2.5%上昇。|ハズレです。', 'ところが、2.5パーセント上昇。ハズレです。'],
  ['d1', '明日のNVIDIAは上がる？|下がる？コメントで予想してね。', '明日のエヌビディアは、上がる？下がる？コメントで、予想してね。'],
  ['d2', 'AIの予想は、こちらで。', 'AIの予想は、こちらで。']],
 'day': [
  ['a1', '1997年8月6日、|Appleが1日で33%上昇。', '1997年8月6日、アップルの株が、いちにちで33パーセント上昇。'],
  ['b1', '宿敵のMicrosoftが、|1億5000万ドルを出資。', '宿敵のマイクロソフトが、1億5千万ドルを出資。'],
  ['b2', '大画面にビル・ゲイツが映ると、|会場はブーイング。', '大画面にビル・ゲイツが映ると、会場はブーイング。'],
  ['c1', 'それでも株価は一気に、|19.75ドルから26.31ドルへ。', 'それでも株価は一気に、19.75ドルから、26.31ドルへ。'],
  ['d1', 'あの日から今日まで、|株価は1,471倍になりました。', 'あの日から今日まで、株価は、1471倍になりました。'],
  ['e1', 'あなたなら、|あの日、買えましたか？', 'あなたなら、あの日、買えましたか？'],
  ['e2', '今日の株を、AIはどう見る？|答えは、こちらで。', '今日の株を、AIはどう見る？答えは、こちらで。']]}}
# 画面上的字
UI = {
 'zh-TW': dict(html='zh-Hant', font='assets/fonts/IBMPlexSansTC-Bold.woff2', answer='對答案', day='那一天', lane='AI 預測範圍', asks=['AI 昨天說', 'AI 說', 'AI 也說'],
  stocks={'NVDA': ('輝達', '會漲'), 'ABNB': ('Airbnb', '會跌'), 'AMD': ('AMD', '會跌')}, hours=['上午 11 點', '中午 12 點', '下午 1 點', '下午 2 點', '下午 3 點'],
  close='收盤', right='猜對了', wrong='猜錯了', end='明天<br>換你猜', note='非投資建議，旁白由 AI 配音', sample='樣片：AI 預測為示例，股價為真實',
  date='1997 年 8 月 6 日', hook='蘋果<br>一天漲 33%', that='蘋果當天', who='死對頭微軟', saved='出錢救了<br>蘋果', money='1.5 億美元', boo='噓', lo='19.75', hi='26.31 美元',
  year='到了 {} 年底', now='那天之後，到今天', times='{} 倍', q=('如果是你', '那天<br>敢買嗎？'), qball=(720, 470)),
 'en': dict(html='en', font='assets/fonts/IBMPlexSansTC-Bold.woff2', answer='Results', day='That day', big=112, lane='AI forecast range', asks=['Yesterday, AI said', 'AI said', 'AI also said'],
  stocks={'NVDA': ('NVIDIA', 'goes up'), 'ABNB': ('Airbnb', 'goes down'), 'AMD': ('AMD', 'goes down')}, hours=['11 a.m.', 'Noon', '1 p.m.', '2 p.m.', '3 p.m.'],
  close='closed', right='Right', wrong='Wrong', end='Your turn<br>to guess', note='Not investment advice. AI voice.', sample='Sample: AI calls are examples, prices are real',
  date='August 6, 1997', hook='Apple jumps<br>33% in a day', that='Apple that day', who='Its biggest rival', saved='Microsoft<br>saved Apple', money='$150 million', boo='Boo', lo='$19.75', hi='$26.31',
  year='By the end of {}', now='From that day to today', times='{}x', q=('That day in 1997', 'Would you<br>have bought?'), qball=(230, 770)),
 'ja': dict(html='ja', font='assets/fonts/IBMPlexSansJP-Bold.woff2', answer='答え合わせ', day='あの日', lane='AIの予想レンジ', asks=['昨日のAI予想', 'AIの予想', 'AIの予想'],
  stocks={'NVDA': ('NVIDIA', '上がる'), 'ABNB': ('Airbnb', '下がる'), 'AMD': ('AMD', '下がる')}, hours=['午前11時', '正午', '午後1時', '午後2時', '午後3時'],
  close='終値', right='正解', wrong='ハズレ', end='次は<br>あなたの番', note='投資助言ではありません。音声はAIです。', sample='サンプル：AI予想は例、株価は実際のもの',
  date='1997年8月6日', hook='Appleが<br>1日で33%上昇', that='この日のApple', who='宿敵Microsoftが', saved='Appleを<br>救った', money='1.5億ドル', boo='ブー', lo='19.75', hi='26.31ドル',
  year='{}年末には', now='あの日から今日まで', times='{}倍', q=('あの日、あなたなら', '買えた？'), qball=(230, 740)),
}
