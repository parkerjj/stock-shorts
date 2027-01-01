"""把做好的视频发出去：publish.py 语言 栏目 [视频文件]
每个平台走哪条路（都是免费的）：YouTube 用官方接口；X、TikTok、Instagram 用 Buffer；Facebook、Threads 用 Zernio；Telegram 用官方机器人。
同样的内容发过就跳过，所以失败了可以放心重跑。"""
import json, os, sys, time, uuid
from base64 import b64encode
import requests
import answer
from posts import NOTE, POSTS

WHERE = {'en': ['youtube', 'twitter', 'tiktok', 'telegram'], 'ja': ['youtube'], 'zh-TW': ['instagram', 'facebook', 'threads']}
LINKED = {'youtube', 'facebook', 'telegram'}      # 这几个平台正文里放网址；其余的网址在主页上
CHANNEL = '@AIPredictStock'                       # Telegram 频道

def ok(r):
    if not r.ok: raise RuntimeError(f'{r.status_code} {r.text[:400]}')
    return r.json() if r.content else {}
def wait(check, minutes=15):
    """每 10 秒看一次，直到 check 返回网址"""
    for _ in range(minutes * 6):
        url = check()
        if url is not None: return url
        time.sleep(10)
    raise RuntimeError('等太久了，去平台上看一眼有没有发出去')

def youtube(video, title, text, tags, lang):
    tok = ok(requests.post('https://oauth2.googleapis.com/token', data=dict(client_id=os.environ['YOUTUBE_CLIENT_ID'], client_secret=os.environ['YOUTUBE_CLIENT_SECRET'],
             refresh_token=os.environ['YOUTUBE_TOKEN_' + lang.replace('-', '_').upper()], grant_type='refresh_token')))['access_token']
    H = {'Authorization': f'Bearer {tok}'}; api = 'https://www.googleapis.com/youtube/v3/'
    box = ok(requests.get(api + 'channels', headers=H, params=dict(part='contentDetails', mine='true')))['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    r = requests.get(api + 'playlistItems', headers=H, params=dict(part='snippet', playlistId=box, maxResults=20))
    for i in ok(r)['items'] if r.status_code != 404 else []:      # 新频道一条视频都没有时是 404
        if i['snippet']['title'] == title: return '发过了 https://youtube.com/shorts/' + i['snippet']['resourceId']['videoId']
    body = dict(snippet=dict(title=title, description=text, tags=tags, categoryId='27', defaultLanguage=lang, defaultAudioLanguage=lang),
                status=dict(privacyStatus='public', selfDeclaredMadeForKids=False, containsSyntheticMedia=True))
    r = requests.post('https://www.googleapis.com/upload/youtube/v3/videos', headers=H, params=dict(uploadType='resumable', part='snippet,status'), json=body); ok(r)
    v = ok(requests.put(r.headers['Location'], headers=H | {'Content-Type': 'video/mp4'}, data=open(video, 'rb')))
    if v['status']['privacyStatus'] != 'public': raise RuntimeError('传上去了，但不是公开的：' + v['id'])
    return 'https://youtube.com/shorts/' + v['id']

def buffer(service, video, title, text, tags, lang):
    H = {'Authorization': 'Bearer ' + os.environ['BUFFER_API_KEY']}
    def q(query, **v):
        d = ok(requests.post('https://api.buffer.com', headers=H, json=dict(query=query, variables=v)))
        if d.get('errors'): raise RuntimeError(d['errors'][0]['message'])
        return d['data']
    org = q('{account{organizations{id}}}')['account']['organizations'][0]['id']
    ch = [c['id'] for c in q('query($o:OrganizationId!){channels(input:{organizationId:$o}){id service}}', o=org)['channels'] if c['service'] == service]
    if not ch: raise RuntimeError('Buffer 里还没连这个账号')
    old = q('query($o:OrganizationId!,$c:[ChannelId!]){posts(first:20,input:{organizationId:$o,sort:[{field:createdAt,direction:desc}],filter:{channelIds:$c}}){edges{node{text status externalLink}}}}', o=org, c=ch)
    for e in old['posts']['edges']:
        if e['node']['text'].strip() == text.strip() and e['node']['status'] != 'error': return f'发过了 {e["node"]["externalLink"] or ""}'
    b = lambda s: b64encode(s.encode()).decode()
    a = ok(requests.post('https://uploads.buffer.com/uploads', data=open(video, 'rb'), headers=H | {'Tus-Resumable': '1.0.0', 'Content-Type': 'application/offset+octet-stream',
           'Upload-Length': str(os.path.getsize(video)), 'Upload-Metadata': f'filename {b(os.path.basename(video))},organizationId {b(org)}'}))
    # X 没有要求标 AI，不申报；其他平台要求标，或者标了不影响推荐，都留着
    meta = {'twitter': dict(isAiGenerated=False), 'tiktok': dict(isAiGenerated=True, isBrandOrganic=True), 'instagram': dict(type='reel', shouldShareToFeed=True, isAiGenerated=True)}[service]
    p = q('mutation($i:CreatePostInput!){createPost(input:$i){...on PostActionSuccess{post{id}} ...on MutationError{message}}}',
          i=dict(channelId=ch[0], text=text, schedulingType='automatic', mode='shareNow', assets=[dict(video=dict(id=a['id']))], metadata={service: meta}))['createPost']
    if 'post' not in p: raise RuntimeError(p['message'])
    def check():
        x = q('query($i:PostId!){post(input:{id:$i}){status externalLink error{message}}}', i=p['post']['id'])['post']
        if x['status'] == 'error': raise RuntimeError(x['error']['message'])
        return (x['externalLink'] or '已发出') if x['status'] == 'sent' else None
    return wait(check)

def zernio(service, video, title, text, tags, lang):
    api, H = 'https://api.zernio.com/v2/', {'Authorization': 'Bearer ' + os.environ['ZERNIO_API_KEY']}
    acc = ok(requests.get(api + 'accounts', headers=H, params=dict(platform=service)))['data']
    if not acc: raise RuntimeError('Zernio 里还没连这个账号')
    for x in ok(requests.get(api + 'posts', headers=H, params=dict(accountId=acc[0]['id'], limit=20)))['data']:
        if (x.get('content') or '').strip() == text.strip() and x['status'] not in ('failed', 'cancelled'): return '发过了'
    u = ok(requests.post(api + 'media/uploads', headers=H | {'Idempotency-Key': str(uuid.uuid4())}, json=dict(filename=os.path.basename(video), contentType='video/mp4', size=os.path.getsize(video))))
    ok2 = requests.put(u['uploadUrl'], data=open(video, 'rb'), headers={'Content-Type': 'video/mp4'}); ok2.raise_for_status()
    url = ok(requests.post(api + f'media/uploads/{u["id"]}/complete', headers=H))['url']
    opt = dict(isAiGenerated=True) | (dict(contentType='reel', title=title) if service == 'facebook' else {})
    p = ok(requests.post(api + 'posts', headers=H | {'Idempotency-Key': str(uuid.uuid4())}, json=dict(content=text, mediaItems=[dict(type='video', url=url)], publishNow=True,
           platforms=[dict(platform=service, accountId=acc[0]['id'], platformOptions=opt)])))
    def check():
        x = ok(requests.get(api + 'posts/' + p['id'], headers=H))['platforms'][0]
        if x['status'] in ('failed', 'cancelled'): raise RuntimeError(str(x['error']))
        return (x['platformPostUrl'] or '已发出') if x['status'] == 'published' else None
    return wait(check)

def telegram(video, title, text, tags, lang):
    r = requests.post(f'https://api.telegram.org/bot{os.environ["TELEGRAM_BOT_TOKEN"]}/sendVideo', files={'video': open(video, 'rb')},
                      data=dict(chat_id=CHANNEL, caption=text, width=1080, height=1920, supports_streaming='true'))
    return f'https://t.me/{CHANNEL[1:]}/{ok(r)["result"]["message_id"]}'

def send(to, lang, film, video):
    title, text, tags = answer.post(lang) if film == 'answer' else POSTS[lang][film]
    link = f'https://www.aipredictstock.com/{lang}?utm_source={to}&utm_medium=social&utm_campaign={film}'
    text = '\n\n'.join([text, *([link] if to in LINKED else []), NOTE[lang], ' '.join('#' + t for t in tags)])
    if to == 'youtube': return youtube(video, title, text, tags, lang)
    if to == 'telegram': return telegram(video, title, text, tags, lang)
    return (zernio if to in ('facebook', 'threads') else buffer)(to, video, title, text, tags, lang)

if __name__ == '__main__':
    lang, film = sys.argv[1:3]
    if film == 'answer' and answer.TODAY.get('sample'): sys.exit('这是示例，不能发')
    video = sys.argv[3] if len(sys.argv) > 3 else f'final/{lang}-{film}.mp4'; bad = 0
    for to in WHERE[lang]:
        # Telegram 查不到发过什么，所以放在最后，前面全成功才发，重跑也不会重复
        if to == 'telegram' and bad: print('Telegram：前面有没发成的，先不发'); continue
        try: print(f'{to}：{send(to, lang, film, video)}')
        except Exception as e: bad += 1; print(f'{to}：没发成，{type(e).__name__} {e}')
    sys.exit(bad > 0)
