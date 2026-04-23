import os, datetime, sys

from kivy.config import Config
Config.set("graphics", "allow_screensaver", "0")
Config.set("kivy",     "log_level",        "warning")

from kivy.app               import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout     import BoxLayout
from kivy.uix.gridlayout    import GridLayout
from kivy.uix.scrollview    import ScrollView
from kivy.uix.label         import Label
from kivy.uix.button        import Button
from kivy.uix.textinput     import TextInput
from kivy.uix.widget        import Widget
from kivy.uix.modalview     import ModalView
from kivy.graphics          import Color, RoundedRectangle, Rectangle
from kivy.clock             import Clock
from kivy.metrics           import dp, sp
from kivy.core.window       import Window
from kivy.core.text         import LabelBase
from kivy.animation         import Animation
from kivy.utils             import platform

IS_ANDROID = (platform == "android")
IS_WIN     = (platform == "win")

def _reg():
    # ── NanumBarunGothicBold 단일 폰트 고정 ──
    # 스크립트와 같은 폴더에 NanumBarunGothicBold.ttf 가 있으면 그것만 사용.
    # 없으면 OS별 대체 폰트로 순차 탐색.
    try:    base = os.path.dirname(os.path.abspath(__file__))
    except: base = os.getcwd()

    PREFERRED = os.path.join(base, "NanumBarunGothicBold.ttf")   # ← 첨부 폰트 우선
    fallbacks = [
        "/usr/share/fonts/truetype/nanum/NanumBarunGothicBold.ttf",
        "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
        "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/system/fonts/NotoSansCJK-Regular.ttc",
        "/system/fonts/DroidSansFallback.ttf",
        "/System/Library/Fonts/AppleSDGothicNeo.ttc",
        "C:/Windows/Fonts/malgunbd.ttf",
        "C:/Windows/Fonts/malgun.ttf",
    ]

    for p in [PREFERRED] + fallbacks:
        if p and os.path.exists(p):
            try:
                LabelBase.register("KR", fn_regular=p)
                print(f"[폰트] 등록 성공: {p}")
                return "KR"
            except Exception as e:
                print(f"[폰트] 등록 실패 {p}: {e}")
    print("[폰트] 한글 폰트를 찾을 수 없습니다.")
    return None
KF = _reg()

_S = [1.0]

def _init_scale(*_):
    w = Window.width
    h = Window.height
    sw = w / 1920.0
    sh = h / 1080.0
    s  = min(sw, sh)
    _S[0] = max(1.1, min(s, 2.8))
    print(f"[스케일] {w}x{h} → {_S[0]:.2f}  fs(13)={fs(13)}  rq(44)={int(rq(44))}")

def S():    return _S[0]
def fs(b):  return max(13, int(b * _S[0]))
def rp(b):  return dp(max(2, b * _S[0]))
def rq(b):  return dp(max(2, b * _S[0]))

C = {
    "surf":  (1,   1,   1,   1),
    "surf2": (.94, .96, 1,   1),
    "pri_l": (.92, .94, 1,   1),
    "pri":   (.23, .44, .91, 1),
    "ok":    (.13, .77, .37, 1),
    "dang":  (.93, .26, .26, 1),
    "warn":  (.96, .62, .04, 1),
    "t1":    (.12, .16, .24, 1),
    "t2":    (.39, .45, .55, 1),
    "t3":    (.58, .63, .72, 1),
    "clk":   (.12, .23, .54, 1),
    "white": (1,   1,   1,   1),
    "amb2":  (.88, .95, .70, 1),
    "prep":  (.99, .96, .88, 1),
    "prep2": (.99, .92, .70, 1),
}
def h2r(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2],16)/255 for i in (0,2,4)) + (1,)

EXAM_TYPES = ["1학기 중간시험","1학기 기말시험","2학기 중간시험","2학기 기말시험"]
GRADES     = ["1학년","2학년","3학년"]
CLASSES    = [f"{i}반" for i in range(1,16)]
SUBJECTS   = ["국어","수학","영어","사회","과학","역사","도덕","기·가","한문"]
NOTICES    = [
    "모든 전자기기(휴대폰,태블릿,이어폰,스마트워치 등)는 담임선생님께 제출",
    "예비종이 울리면 자기 자리에 앉기",
    "지필평가 답안은 OMR카드에 컴퓨터용 수성 사인펜만 사용",
    "OMR카드 예비마킹 금지 (중복답안으로 불이익 발생)",
    "서술형 답안은 검정색 볼펜, 틀린 경우 두 줄 긋기",
    "서술형 답을 모를 경우 빈칸으로 두지 않고 '모름'이라고 작성",
    "부정행위 절대 금지!! (협조자도 0점 처리됨.)",
    "고사 중 화장실 사용 금지 → 쉬는 시간에 꼭 다녀오기",
]
N = 3

def make_sched(subjects, sh_=9, sm_=0, lesson=45, brk=10, prep=5):
    rows = []; cur = datetime.datetime(2000,1,1,sh_,sm_)
    for i in range(1, N+1):
        if i == 1:
            ps = cur - datetime.timedelta(minutes=prep)
            rows.append({"label":"1교시 쉬는시간","disp":"쉬는시간",
                         "time":f"{ps:%H:%M}~{cur:%H:%M}",
                         "subject":"","is_break":True,"period":1})
        end = cur + datetime.timedelta(minutes=lesson)
        rows.append({"label":f"{i}교시","disp":f"{i}교시",
                     "time":f"{cur:%H:%M}~{end:%H:%M}",
                     "subject":subjects[i-1] if i-1<len(subjects) else "",
                     "is_break":False,"period":i})
        if i < N:
            ns = end + datetime.timedelta(minutes=brk)
            rows.append({"label":f"{i+1}교시 쉬는시간","disp":"쉬는시간",
                         "time":f"{end:%H:%M}~{ns:%H:%M}",
                         "subject":"","is_break":True,"period":i+1})
        cur = end + datetime.timedelta(minutes=brk)
    return rows

def time_status(tstr, now=None):
    if now is None: now = datetime.datetime.now()
    try:
        s,e = tstr.split("~")
        sh2,sm2 = map(int,s.split(":")); eh,em = map(int,e.split(":"))
        sd = now.replace(hour=sh2,minute=sm2,second=0,microsecond=0)
        ed = now.replace(hour=eh, minute=em, second=0,microsecond=0)
        rem = int((ed-now).total_seconds())
        if sd<=now<ed and rem>0: return True,rem,sd,ed
        return False,None,sd,ed
    except: return False,None,None,None

def get_curr(sched):
    now = datetime.datetime.now()
    for it in sched:
        c,r,s,e = time_status(it["time"],now)
        if c: return it,r
    return None,None

class St:
    se=None; sg=None; sc=None; st=None
    ss=[None]*N; sn=list(range(len(NOTICES))); sx=""; absent=[]; sched=[]
st = St()
_notified = set()

class Card(BoxLayout):
    def __init__(self, bg="surf", r=12, **kw):
        super().__init__(**kw)
        with self.canvas.before:
            self._c  = Color(*C[bg])
            self._rr = RoundedRectangle(pos=self.pos,size=self.size,radius=[r])
        self.bind(pos=self._u,size=self._u)
    def _u(self,*_): self._rr.pos=self.pos; self._rr.size=self.size
    def recolor(self,rgba): self._c.rgba=rgba

def L(text, bfs=13, bold=True, col="t1", ha="left", va="middle", **kw):
    w = Label(text=text, font_size=fs(bfs), bold=bold,
              color=C[col] if isinstance(col,str) else col,
              halign=ha, valign=va, **kw)
    if KF: w.font_name = KF
    w.bind(size=w.setter("text_size"))
    return w

def Btn(text, bg="pri", fg="white", bfs=13, wd=None, ht=48, cb=None, **kw):
    b = Button(text=text, font_size=fs(bfs), bold=True,
               background_normal="", background_color=C[bg], color=C[fg],
               size_hint=(None,None),
               width=rp(wd or max(80, len(text)*16+24)),
               height=rq(ht), **kw)
    if KF: b.font_name = KF
    if cb: b.bind(on_press=cb)
    return b

def Div():
    w = Widget(size_hint_y=None, height=dp(2))
    with w.canvas:
        Color(.78,.82,.92,1); r = Rectangle(pos=w.pos,size=w.size)
    w.bind(pos=lambda ww,_:setattr(r,"pos",ww.pos),
           size=lambda ww,_:setattr(r,"size",ww.size))
    return w

def SecHdr(text):
    row = BoxLayout(orientation="horizontal",size_hint_y=None,height=rq(34),spacing=rp(6))
    bar = Widget(size_hint=(None,None),width=rp(6),height=rq(22))
    with bar.canvas:
        Color(*C["pri"]); rc = Rectangle(pos=bar.pos,size=bar.size)
    bar.bind(pos=lambda w,_:setattr(rc,"pos",w.pos),
             size=lambda w,_:setattr(rc,"size",w.size))
    row.add_widget(bar); row.add_widget(L(text,bfs=13,bold=True,col="t1"))
    return row

def CtHdr(text, col="pri"):
    row = BoxLayout(orientation="horizontal",size_hint_y=None,height=rq(36),spacing=rp(6))
    bar = Widget(size_hint=(None,None),width=rp(6),height=rq(24))
    with bar.canvas:
        Color(*C[col]); rc = Rectangle(pos=bar.pos,size=bar.size)
    bar.bind(pos=lambda w,_:setattr(rc,"pos",w.pos),
             size=lambda w,_:setattr(rc,"size",w.size))
    row.add_widget(bar); row.add_widget(L(text,bfs=15,bold=True,col=col))
    return row

def ChipGroup(opts, selected, on_sel, cols=5):
    n_rows = -(-len(opts)//cols)
    row_h  = rq(44)
    gap    = rp(5)
    total_h = n_rows*row_h + max(0,n_rows-1)*gap
    g = GridLayout(cols=cols,size_hint=(1,None),height=total_h,spacing=gap)
    all_ = []
    def sel(b,v):
        on_sel(v)
        for c in all_: c.background_color=C["surf2"]; c.color=C["t2"]
        b.background_color=C["pri"]; b.color=C["white"]
    for o in opts:
        c = Button(text=o, font_size=fs(12), bold=True,
                   background_normal="",
                   background_color=C["pri"] if o==selected else C["surf2"],
                   color=C["white"] if o==selected else C["t2"],
                   size_hint_x=1,size_hint_y=None,height=row_h)
        if KF: c.font_name=KF
        c.bind(on_press=lambda b,v=o:sel(b,v))
        all_.append(c); g.add_widget(c)
    return g

_CHOSEONG  = list("ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ")
_JUNGSEONG = list("ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ")
_JONGSEONG = [" ","ㄱ","ㄲ","ㄳ","ㄴ","ㄵ","ㄶ","ㄷ","ㄹ","ㄺ","ㄻ","ㄼ","ㄽ","ㄾ","ㄿ","ㅀ","ㅁ","ㅂ","ㅄ","ㅅ","ㅆ","ㅇ","ㅈ","ㅊ","ㅋ","ㅌ","ㅍ","ㅎ"]
_KN = [["ㅂ","ㅈ","ㄷ","ㄱ","ㅅ","ㅛ","ㅕ","ㅑ","ㅐ","ㅔ"],
       ["ㅁ","ㄴ","ㅇ","ㄹ","ㅎ","ㅗ","ㅓ","ㅏ","ㅣ"],
       ["ㅋ","ㅌ","ㅊ","ㅍ","ㅠ","ㅜ","ㅡ"]]
_KS = [["ㅃ","ㅉ","ㄸ","ㄲ","ㅆ","ㅛ","ㅕ","ㅑ","ㅒ","ㅖ"],
       ["ㅁ","ㄴ","ㅇ","ㄹ","ㅎ","ㅗ","ㅓ","ㅏ","ㅣ"],
       ["ㅋ","ㅌ","ㅊ","ㅍ","ㅠ","ㅜ","ㅡ"]]

def _compose(buf):
    result=""; i=0
    while i<len(buf):
        c=buf[i]
        if c in _CHOSEONG:
            cho=_CHOSEONG.index(c)
            if i+1<len(buf) and buf[i+1] in _JUNGSEONG:
                jung=_JUNGSEONG.index(buf[i+1])
                if i+2<len(buf) and buf[i+2] in _JONGSEONG[1:]:
                    if i+3<len(buf) and buf[i+3] in _JUNGSEONG:
                        result+=chr(0xAC00+cho*21*28+jung*28); i+=2
                    else:
                        jong=_JONGSEONG.index(buf[i+2])
                        result+=chr(0xAC00+cho*21*28+jung*28+jong); i+=3
                else:
                    result+=chr(0xAC00+cho*21*28+jung*28); i+=2
            else: result+=c; i+=1
        else: result+=c; i+=1
    return result

def show_kor_keyboard(init_text="", title="입력", on_done=None):
    mv = ModalView(size_hint=(.92,.60),
                   pos_hint={"center_x":.5,"center_y":.35},
                   background_color=(0,0,0,0),
                   overlay_color=(0,0,0,.5),
                   auto_dismiss=False)
    root = Card(bg="surf", r=12, orientation="vertical",
                padding=rp(10), spacing=rq(5), size_hint=(1,1))
    root.add_widget(L(title,bfs=13,bold=True,col="pri",ha="center",
                      size_hint_y=None,height=rq(26)))
    preview = TextInput(text=init_text,font_size=fs(15),multiline=False,
                        readonly=True,size_hint_y=None,height=rq(42),
                        background_color=C["pri_l"],foreground_color=C["t1"])
    if KF: preview.font_name=KF
    root.add_widget(preview)
    jamo=[]; shift=[False]
    def refresh(): preview.text=_compose(jamo)
    def press(key):
        if key=="⌫":
            if jamo: jamo.pop()
        elif key=="공백": jamo.append(" ")
        elif key=="SHIFT": shift[0]=not shift[0]; rebuild(); return
        else: jamo.append(key)
        refresh()
    key_area=BoxLayout(orientation="vertical",spacing=rq(3))
    def rebuild():
        key_area.clear_widgets()
        rows=_KS if shift[0] else _KN
        for row in rows:
            r=BoxLayout(orientation="horizontal",spacing=rp(3),
                        size_hint_y=None,height=rq(44))
            for k in row:
                b=Button(text=k,font_size=fs(14),background_normal="",
                         background_color=C["surf2"],color=C["t1"],bold=True)
                if KF: b.font_name=KF
                b.bind(on_press=lambda b,k=k:press(k))
                r.add_widget(b)
            key_area.add_widget(r)
        last=BoxLayout(orientation="horizontal",spacing=rp(3),
                       size_hint_y=None,height=rq(44))
        sb=Button(text="⇧"+(" ON" if shift[0] else ""),font_size=fs(11),
                  background_normal="",size_hint_x=1.4,bold=True,
                  background_color=C["pri"] if shift[0] else C["surf2"],
                  color=C["white"] if shift[0] else C["t1"])
        if KF: sb.font_name=KF
        sb.bind(on_press=lambda b:press("SHIFT"))
        sp_=Button(text="공백",font_size=fs(13),background_normal="",bold=True,
                   background_color=C["surf2"],color=C["t1"],size_hint_x=3.5)
        if KF: sp_.font_name=KF
        sp_.bind(on_press=lambda b:press("공백"))
        bs=Button(text="⌫",font_size=fs(14),background_normal="",bold=True,
                  background_color=C["dang"],color=C["white"],size_hint_x=1.4)
        if KF: bs.font_name=KF
        bs.bind(on_press=lambda b:press("⌫"))
        last.add_widget(sb); last.add_widget(sp_); last.add_widget(bs)
        key_area.add_widget(last)
    rebuild(); root.add_widget(key_area)
    btns=BoxLayout(orientation="horizontal",size_hint_y=None,height=rq(44),spacing=rp(10))
    btns.add_widget(Btn("취소",bg="surf2",fg="t2",bfs=12,wd=100,ht=40,
                        cb=lambda *_:mv.dismiss()))
    def done(*_):
        txt=_compose(jamo)
        if on_done: on_done(txt)
        mv.dismiss()
    btns.add_widget(Btn("완료",bg="pri",fg="white",bfs=12,wd=100,ht=40,cb=done))
    root.add_widget(btns)
    mv.add_widget(root); mv.open()

def _do_exit(*_):
    try: App.get_running_app().stop()
    except: pass
    Window.close()

def show_exit_popup():
    mv=ModalView(size_hint=(.6,None),height=rq(200),
                 background_color=(0,0,0,0),overlay_color=(0,0,0,.55),auto_dismiss=True)
    card=Card(bg="surf",r=14,orientation="vertical",
              padding=rp(22),spacing=rq(16),size_hint=(1,1))
    card.add_widget(L("프로그램을 종료하시겠습니까?",bfs=16,bold=True,
                       col="t1",ha="center",size_hint_y=None,height=rq(32)))
    btns=BoxLayout(orientation="horizontal",size_hint_y=None,height=rq(48),spacing=rp(12))
    btns.add_widget(Btn("취소",bg="surf2",fg="t2",bfs=14,wd=110,ht=44,
                        cb=lambda *_:mv.dismiss()))
    btns.add_widget(Btn("종료",bg="dang",fg="white",bfs=14,wd=110,ht=44,
                        cb=_do_exit))
    card.add_widget(btns); mv.add_widget(card); mv.open()

def show_notice_popup(title,subtitle,body_text,bg_key="warn",auto_close=8):
    mv=ModalView(size_hint=(.82,.58),pos_hint={"center_x":.5,"center_y":.5},
                 background_color=(0,0,0,0),overlay_color=(0,0,0,.60),auto_dismiss=True)
    outer=BoxLayout(orientation="vertical",size_hint=(1,1))
    hdr=Card(bg=bg_key,r=0,orientation="vertical",
             padding=(rp(24),rq(16)),spacing=rq(8),size_hint_y=.55)
    hdr.recolor(C[bg_key])
    hdr.add_widget(L("[ 예비령 ]" if bg_key=="warn" else "[ 종료 5분전 ]",
                     bfs=13,bold=True,col=(1,1,1,.9),ha="center",
                     size_hint_y=None,height=rq(26)))
    hdr.add_widget(L(title,bfs=26,bold=True,col="white",ha="center",va="middle"))
    hdr.add_widget(L(subtitle,bfs=15,bold=True,col=(1,1,1,.9),ha="center",
                     size_hint_y=None,height=rq(28)))
    outer.add_widget(hdr)
    body=Card(bg="surf",r=0,orientation="vertical",
              padding=(rp(18),rq(14)),spacing=rq(10),size_hint_y=.45)
    body.add_widget(L(body_text,bfs=14,bold=True,col="t2",ha="center",va="middle"))
    bar_out=Widget(size_hint_y=None,height=rq(6))
    with bar_out.canvas:
        Color(.9,.9,.92,1); br=RoundedRectangle(pos=bar_out.pos,size=bar_out.size,radius=[3])
    bar_out.bind(pos=lambda w,_:setattr(br,"pos",w.pos),
                 size=lambda w,_:setattr(br,"size",w.size))
    bar_fill=Widget(size_hint=(None,None),height=rq(6),width=0)
    with bar_fill.canvas:
        Color(*C[bg_key]); bf=RoundedRectangle(pos=bar_fill.pos,size=bar_fill.size,radius=[3])
    bar_fill.bind(pos=lambda w,_:setattr(bf,"pos",w.pos),
                  size=lambda w,_:setattr(bf,"size",w.size))
    bw=BoxLayout(orientation="horizontal",size_hint_y=None,height=rq(6))
    bw.add_widget(bar_fill); bw.add_widget(Widget())
    body.add_widget(bar_out); body.add_widget(bw)
    cnt_lbl=L(f"{auto_close}초 후 닫힙니다",bfs=12,bold=True,col="t3",ha="center",
              size_hint_y=None,height=rq(20))
    body.add_widget(cnt_lbl)
    outer.add_widget(body); mv.add_widget(outer)
    outer.opacity=0; mv.open()
    Animation(opacity=1,duration=.25,transition="out_quad").start(outer)
    rem=[auto_close]; tw=[0]
    def _sb(w,v):
        if tw[0]==0: tw[0]=v; bar_fill.width=v
    bar_out.bind(width=_sb)
    def _cd(dt):
        rem[0]-=1
        if rem[0]>0:
            cnt_lbl.text=f"{rem[0]}초 후 닫힙니다"
            if tw[0]>0: bar_fill.width=tw[0]*rem[0]/auto_close
        else:
            anim=Animation(opacity=0,duration=.2,transition="in_quad")
            anim.bind(on_complete=lambda *_:(mv.dismiss() if mv else None))
            anim.start(outer)
    Clock.schedule_interval(_cd,1)
    Clock.schedule_once(lambda dt:(mv.dismiss() if mv else None),auto_close+.5)

class DashScreen(Screen):
    def __init__(self,**kw):
        super().__init__(**kw)
        self._last_min=-1; self._sched_status_lbls=[]
        Clock.schedule_once(lambda dt: self._init_and_build(), 0)
        Clock.schedule_interval(self._tick,1)

    def _init_and_build(self, *_):
        _init_scale()
        self._build()

    def _build(self):
        self.clear_widgets()
        root=BoxLayout(orientation="vertical",spacing=0)

        top=Card(bg="pri",r=0,orientation="horizontal",
                 size_hint_y=None,height=rq(56),
                 padding=(rp(16),rq(6)),spacing=rp(10))
        tc=BoxLayout(orientation="vertical",size_hint_x=1)
        t1=st.se or "설정 버튼을 눌러 시험 정보를 입력하세요"
        t2=f"{st.sg or ''}  {st.sc or ''}  |  {datetime.datetime.now().strftime('%Y년 %m월 %d일')}"
        tc.add_widget(L(t1,bfs=17,bold=True,col="white",size_hint_y=.6))
        tc.add_widget(L(t2,bfs=12,bold=True,col=(.7,.83,1,1),size_hint_y=.4))
        top.add_widget(tc)
        root.add_widget(top)

        body=BoxLayout(orientation="horizontal",
                       spacing=rp(8),padding=(rp(8),rq(7),rp(8),rq(5)))
        left=BoxLayout(orientation="vertical",spacing=rq(6),size_hint_x=.57)
        left.add_widget(self._banner())
        left.add_widget(self._sched_card())
        left.add_widget(self._attend_card())
        body.add_widget(left)
        right=BoxLayout(orientation="vertical",spacing=rq(6),size_hint_x=.43)
        right.add_widget(self._clock_card())
        right.add_widget(self._notice_card())
        body.add_widget(right)
        root.add_widget(body)

        bot=Card(bg="surf",r=0,orientation="horizontal",
                 size_hint_y=None,height=rq(54),
                 padding=(rp(12),rq(5)),spacing=rp(10))
        bot.add_widget(Widget())
        bot.add_widget(Btn("설정",bg="pri",fg="white",bfs=14,wd=110,ht=42,
                           cb=lambda *_:self.manager.go_settings()))
        bot.add_widget(Btn("종료",bg="dang",fg="white",bfs=14,wd=110,ht=42,
                           cb=lambda *_:show_exit_popup()))
        root.add_widget(bot)
        self.add_widget(root)

    def _banner(self):
        card=Card(bg="pri_l",r=10,orientation="vertical",
                  padding=rp(8),size_hint_y=None,height=rq(58))
        card.add_widget(L(st.se or "시험명 미설정",bfs=24,bold=True,
                           col="pri",ha="center",va="middle"))
        return card

    def _sched_card(self):
        card=Card(bg="surf",r=10,orientation="vertical",
                  padding=rp(10),spacing=rq(4),size_hint_y=.54)
        card.add_widget(CtHdr("시험 시간표"))
        if not st.sched:
            card.add_widget(L("설정에서 과목을 선택하면 시간표가 자동 생성됩니다",
                               bfs=12,bold=True,col="warn",ha="center",va="middle"))
            return card

        hdr=BoxLayout(orientation="horizontal",size_hint_y=None,height=rq(28))
        for t,sx in [("교시",.18),("시간",.32),("과목",.22),("상태",.28)]:
            hdr.add_widget(L(t,bfs=12,bold=True,col="pri",ha="center",size_hint_x=sx))
        card.add_widget(hdr); card.add_widget(Div())

        now=datetime.datetime.now()
        self._sched_status_lbls=[]
        for item in st.sched:
            ib=item["is_break"]
            curr,rem,sd,ed=time_status(item["time"],now)
            rbg=("prep2" if ib else "amb2") if curr else ("prep" if ib else "surf2")
            if curr and rem is not None:
                st_txt="쉬는시간" if ib else "진행중"
                st_col=(.70,.40,0,1) if ib else C["warn"]
            elif ed and now>ed: st_txt="종료";  st_col=C["ok"]
            elif sd and now<sd: st_txt="대기중"; st_col=C["t3"]
            else:               st_txt="";      st_col=C["t3"]
            l_col=(.70,.40,0,1) if ib else (C["warn"] if curr else C["pri"])
            disp=item["disp"]
            if curr and not ib: disp="▶"+disp

            row_h = rq(38) if curr else rq(32)
            row=Card(bg=rbg,r=5,orientation="horizontal",size_hint_y=None,height=row_h)
            lbl_pd=L(disp,bfs=13,bold=True,col=l_col,ha="center",size_hint_x=.18)
            lbl_st=L(st_txt,bfs=13,bold=True,col=st_col,ha="center",size_hint_x=.28)
            row.add_widget(lbl_pd)
            row.add_widget(L(item["time"].replace("~"," ~ "),bfs=12,bold=True,
                              col="t2",ha="center",size_hint_x=.32))
            row.add_widget(L(item.get("subject",""),bfs=14,bold=True,
                              col="t1",ha="center",size_hint_x=.22))
            row.add_widget(lbl_st)
            card.add_widget(row)
            self._sched_status_lbls.append((item,lbl_st,lbl_pd))
        return card

    def _attend_card(self):
        card=Card(bg="surf",r=10,orientation="vertical",
                  padding=rp(10),spacing=rq(6),size_hint_y=.46)
        card.add_widget(CtHdr("응시 현황"))
        total=st.st; na=len(st.absent)
        np_=(total-na) if total is not None else None
        stats=BoxLayout(orientation="horizontal",size_hint_y=None,height=rq(80),spacing=rp(8))
        for val,lbl_,bgc,fc in [
            (total,"재적",C["surf2"],C["t1"]),
            (np_,"응시",h2r("F0FDF4"),C["ok"]),
            (na,"결시",h2r("FFF5F5"),C["dang"]),
        ]:
            pill=Card(bg="surf",r=8,orientation="vertical",padding=rp(5))
            pill.recolor(bgc)
            pill.add_widget(L(str(val) if val is not None else "-",
                               bfs=28,bold=True,col=fc,ha="center"))
            pill.add_widget(L(lbl_,bfs=13,bold=True,col="t3",ha="center"))
            stats.add_widget(pill)
        card.add_widget(stats)
        card.add_widget(L("결시자 명단",bfs=12,bold=True,col="t2",
                           size_hint_y=None,height=rq(22)))
        sv=ScrollView(do_scroll_x=False)
        box=BoxLayout(orientation="vertical",size_hint_y=None,spacing=rq(3))
        box.bind(minimum_height=box.setter("height"))
        if st.absent:
            tc2={"질병결시":C["pri"],"미인정결시":C["warn"],"출석인정결시":C["ok"],"기타결시":C["t3"]}
            for idx,a in enumerate(st.absent):
                bgc2=h2r("FFF5F5") if idx%2==0 else h2r("FEE2E2")
                row=Card(bg="surf",r=4,orientation="horizontal",
                         size_hint_y=None,height=rq(34),padding=(rp(4),0))
                row.recolor(bgc2)
                atype=a.get("type","병결")
                
                # 1. 번호: 너비를 조금 줄여 밀착 준비
                row.add_widget(L(f"{a.get('num','')}번",bfs=13,bold=True,
                                 col="dang",ha="center",size_hint_x=None,width=rp(50))) # ← 수정(너비 조절)

                # 2. 이름: 왼쪽 정렬(ha="left")로 바꾸고 너비를 고정하여 뒤에 올 항목을 끌어당김
                row.add_widget(L(a.get("name","-"),bfs=13,bold=True,col="t1",
                                 ha="left",size_hint_x=None,width=rp(70))) # ← 수정(정렬 및 너비 고정)

                # 3. 결시종류: 왼쪽 정렬(ha="left")로 이름 바로 뒤에 붙게 함
                row.add_widget(L(f"[{atype}]",bfs=12,bold=True,
                                 col=tc2.get(atype,C["t3"]),ha="left", # ← 수정(중앙에서 왼쪽 정렬로)
                                 size_hint_x=None,width=rp(100))) # ← 수정(너비 고정)

                # 4. 여백 처리: 나머지 공간을 다 채워서 위 세 항목을 왼쪽으로 밀어붙임
                row.add_widget(Widget()) # ← 추가(가장 중요: 오른쪽 빈 공간을 차지함)
                
                box.add_widget(row)
        else:
            box.add_widget(L("결시자 없음",bfs=13,bold=True,col="t3",ha="center",
                              size_hint_y=None,height=rq(32)))
        sv.add_widget(box); card.add_widget(sv)
        return card

    def _clock_card(self):
        card=Card(bg="clk",r=10,orientation="vertical",
                  padding=rp(12),spacing=rq(4),size_hint_y=.36)
        card.add_widget(L("현재 시각",bfs=14,bold=True,col=(.75,.88,1,1),
                           ha="center",size_hint_y=None,height=rq(24)))

        self._lbl_clock=Label(
            text="00:00",
            font_size=sp(108),          # ← 더 크게
            bold=True,
            color=(1, 1, 1, 1),         # ← 순백색으로 최대 대비
            halign="center", valign="middle",
            size_hint_y=None, height=rq(88),
            outline_width=2,            # ← 외곽선으로 입체감·가독성 강화
            outline_color=(0.06, 0.14, 0.40, 1),
        )
        # NanumBarunGothicBold 단일 폰트 사용 (ClockFont 대체 제거)
        if KF: self._lbl_clock.font_name = KF
        self._lbl_clock.bind(size=self._lbl_clock.setter("text_size"))
        card.add_widget(self._lbl_clock)

        self._lbl_date=L(datetime.datetime.now().strftime("%Y년 %m월 %d일"),
                         bfs=14,bold=True,col=(.58,.76,.99,1),
                         ha="center",size_hint_y=None,height=rq(24))
        card.add_widget(self._lbl_date)

        sep=Widget(size_hint_y=None,height=dp(2))
        with sep.canvas:
            Color(.18,.31,.60,1); sr=Rectangle(pos=sep.pos,size=sep.size)
        sep.bind(pos=lambda w,_:setattr(sr,"pos",w.pos),
                 size=lambda w,_:setattr(sr,"size",w.size))
        card.add_widget(sep)

        self._lbl_remain=L("대기 중",bfs=18,bold=True,col="t3",
                            ha="center",size_hint_y=None,height=rq(38))
        card.add_widget(self._lbl_remain)
        card.add_widget(Widget())
        info=f"{st.sg or '?학년'}  {st.sc or '?반'}  |  재적 {st.st or '?'}명"
        card.add_widget(L(info,bfs=13,bold=True,col=(.58,.76,.99,1),
                           ha="center",size_hint_y=None,height=rq(22)))
        return card

    def _notice_card(self):
        card=Card(bg="surf",r=10,orientation="vertical",
                  padding=rp(10),spacing=rq(3),size_hint_y=.64)
        card.add_widget(CtHdr("시험 유의사항"))
        sv=ScrollView(do_scroll_x=False)
        box=BoxLayout(orientation="vertical",size_hint_y=None,spacing=rq(1))  # 줄간격 최소화
        box.bind(minimum_height=box.setter("height"))
        items=[NOTICES[i] for i in st.sn if i<len(NOTICES)]
        # 항목 수에 따라 글자 크기 자동 조정 (한눈에 다 보이도록)
        n = len(items) + len([l for l in st.sx.split("\n") if l.strip()])
        if   n <= 4:  item_bfs, row_h_val = 17, 40
        elif n <= 6:  item_bfs, row_h_val = 16, 36
        elif n <= 8:  item_bfs, row_h_val = 15, 33
        else:         item_bfs, row_h_val = 14, 30
        for txt in items:
            row=BoxLayout(orientation="horizontal",
                          size_hint_y=None,height=rq(row_h_val),spacing=rp(5))
            row.add_widget(L("•",bfs=item_bfs,bold=True,col="pri",
                              ha="center",va="middle",
                              size_hint_x=None,width=rp(18)))
            row.add_widget(L(txt,bfs=item_bfs,bold=True,col="t1",ha="left",va="middle",
                              line_height=1.0))
            box.add_widget(row)
        for line in [l for l in st.sx.split("\n") if l.strip()]:
            row2=BoxLayout(orientation="horizontal",
                           size_hint_y=None,height=rq(row_h_val),spacing=rp(5))
            row2.add_widget(L("*",bfs=item_bfs,bold=True,col="warn",
                               ha="center",va="middle",size_hint_x=None,width=rp(18)))
            row2.add_widget(L(line.strip(),bfs=item_bfs,bold=True,col="warn",ha="left",va="middle"))
            box.add_widget(row2)
        sv.add_widget(box); card.add_widget(sv)
        return card

    def _tick(self,dt):
        now=datetime.datetime.now()
        try:
            self._lbl_clock.text=now.strftime("%H:%M")
            self._lbl_date.text=now.strftime("%Y년 %m월 %d일")
        except: pass
        try:
            item,rem=get_curr(st.sched)
            if item and rem is not None:
                mm,ss2=divmod(rem,60)
                if item["is_break"]:
                    txt=f"{item['period']}교시 시작까지  {mm:02d}:{ss2:02d}"
                    color=(.99,.82,.20,1)
                else:
                    txt=f"{item['label']} 종료까지  {mm:02d}:{ss2:02d}"
                    color=(.58,.76,.99,1)
                self._lbl_remain.text=txt; self._lbl_remain.color=color
            else:
                self._lbl_remain.text="대기 중"; self._lbl_remain.color=C["t3"]
        except: pass
        try: self._check_notif(now)
        except: pass
        try:
            cm=now.hour*60+now.minute
            if cm!=self._last_min:
                self._last_min=cm; self._upd_sched(now)
        except: pass

    def _upd_sched(self,now):
        for item,lbl_st,lbl_pd in self._sched_status_lbls:
            ib=item["is_break"]
            curr,rem,sd,ed=time_status(item["time"],now)
            if curr and rem is not None:
                st_txt="쉬는시간" if ib else "진행중"
                st_col=(.70,.40,0,1) if ib else C["warn"]
            elif ed and now>ed: st_txt="종료";  st_col=C["ok"]
            elif sd and now<sd: st_txt="대기중"; st_col=C["t3"]
            else:               st_txt="";      st_col=C["t3"]
            try: lbl_st.text=st_txt; lbl_st.color=st_col
            except: pass

    def _check_notif(self,now):
        global _notified
        if not st.sched: return
        for item in st.sched:
            period=item["period"]; ib=item["is_break"]
            try:
                s,e=item["time"].split("~")
                sh2,sm2=map(int,s.split(":")); eh,em=map(int,e.split(":"))
                sd=now.replace(hour=sh2,minute=sm2,second=0,microsecond=0)
                ed=now.replace(hour=eh, minute=em, second=0,microsecond=0)
            except: continue
            if ib:
                pk=f"prep_{period}"; rem=int((ed-now).total_seconds())
                if sd<=now<ed and rem>0 and pk not in _notified:
                    _notified.add(pk)
                    subj=""
                    for it in st.sched:
                        if not it["is_break"] and it["period"]==period:
                            subj=it.get("subject","") or f"{period}교시"; break
                    show_notice_popup(f"{period}교시  예비령","시험 시작 5분 전입니다",
                        f"{subj}  시험을 준비하세요.",bg_key="warn")
            else:
                subj=item.get("subject","") or f"{period}교시"
                ek=f"end_{period}"; delta=int((ed-now).total_seconds())
                if sd<=now<ed and 290<=delta<=310 and ek not in _notified:
                    _notified.add(ek)
                    show_notice_popup(f"{period}교시  종료 5분 전","시험이 5분 후 종료됩니다",
                        f"{subj}  답안지를 최종 확인하세요.",bg_key="dang")

    def refresh(self):
        _init_scale(); self._build()


class SettingsPopup(ModalView):
    """설정 팝업 — 대시보드 위에 작은 창으로 표시됩니다."""
    def __init__(self, dash_ref, **kw):
        # 창 크기: 화면의 70% 너비 × 82% 높이 (너무 크지 않게)
        super().__init__(
            size_hint=(.70, .84),
            pos_hint={"center_x": .5, "center_y": .5},
            background_color=(0, 0, 0, 0),
            overlay_color=(0, 0, 0, .55),
            auto_dismiss=False,
            **kw
        )
        self._dash = dash_ref
        self._tab  = "basic"
        self._build()

    def _build(self):
        self.clear_widgets()
        outer = Card(bg="surf", r=14, orientation="vertical",
                     size_hint=(1, 1))

        # ── 헤더 ──
        hdr = Card(bg="pri", r=0, orientation="horizontal",
                   size_hint_y=None, height=rq(52),
                   padding=(rp(14), rq(6)), spacing=rp(10))
        hdr.add_widget(L("시험 설정", bfs=16, bold=True, col="white"))
        hdr.add_widget(Widget())
        hdr.add_widget(Btn("적용", bg="white", fg="pri", bfs=13, wd=80, ht=38,
                           cb=self._apply))
        hdr.add_widget(Btn("닫기", bg="surf2", fg="t2", bfs=13, wd=70, ht=38,
                           cb=lambda *_: self.dismiss()))
        outer.add_widget(hdr)

        # ── 탭 바 ──
        tb = BoxLayout(orientation="horizontal", size_hint_y=None, height=rq(44))
        self._tbs = {}
        for key, name in [("basic","기본정보"), ("sched","시간표"),
                           ("notice","유의사항"), ("absent","결시자")]:
            on = (key == self._tab)
            b = Button(text=name, font_size=fs(13), bold=True,
                       background_normal="",
                       background_color=C["pri_l"] if on else C["surf2"],
                       color=C["pri"] if on else C["t3"])
            if KF: b.font_name = KF
            b.bind(on_press=lambda btn, k=key: self._sw(k))
            tb.add_widget(b); self._tbs[key] = b
        outer.add_widget(tb)
        outer.add_widget(Div())

        # ── 탭 내용 ──
        self._tbody = BoxLayout(orientation="vertical")
        outer.add_widget(self._tbody)
        self.add_widget(outer)
        self._render()


    def _sw(self,key):
        self._tab=key
        for k,b in self._tbs.items():
            b.background_color=C["pri_l"] if k==key else C["surf2"]
            b.color=C["pri"] if k==key else C["t3"]
        self._render()

    def _render(self):
        self._tbody.clear_widgets()
        getattr(self,f"_t_{self._tab}")()

    def _t_basic(self):
        sv=ScrollView(do_scroll_x=False)
        b=BoxLayout(orientation="vertical",size_hint_y=None,spacing=rq(9),padding=rp(12))
        b.bind(minimum_height=b.setter("height"))
        b.add_widget(SecHdr("시험 종류"))
        b.add_widget(ChipGroup(EXAM_TYPES,st.se,lambda v:setattr(st,"se",v),cols=2))
        b.add_widget(Div())
        b.add_widget(SecHdr("학년"))
        b.add_widget(ChipGroup(GRADES,st.sg,lambda v:setattr(st,"sg",v),cols=3))
        b.add_widget(Div())
        b.add_widget(SecHdr("반"))
        b.add_widget(ChipGroup(CLASSES,st.sc,lambda v:setattr(st,"sc",v),cols=5))
        b.add_widget(Div())
        b.add_widget(SecHdr("재적 인원"))
        b.add_widget(ChipGroup([f"{n}명" for n in range(15,43)],
                               f"{st.st}명" if st.st else None,
                               lambda v:setattr(st,"st",int(v.replace("명",""))),cols=7))
        b.add_widget(Div())
        b.add_widget(Widget(size_hint_y=None,height=rq(24)))
        sv.add_widget(b); self._tbody.add_widget(sv)

    def _t_sched(self):
        sv=ScrollView(do_scroll_x=False)
        b=BoxLayout(orientation="vertical",size_hint_y=None,spacing=rq(10),padding=rp(12))
        b.bind(minimum_height=b.setter("height"))
        b.add_widget(SecHdr(f"교시별 과목 선택 ({N}교시 고정)"))
        n_cols=5
        chip_rows=-(-len(SUBJECTS)//n_cols)
        chip_h=rq(44)*chip_rows+rp(5)*(chip_rows-1)
        for i in range(N):
            cur=st.ss[i] if i<len(st.ss) else None
            card_h=rq(28+28+10)+chip_h+rq(14)
            pc=Card(bg="surf",r=8,orientation="vertical",
                    size_hint_y=None,height=card_h,padding=rp(10),spacing=rq(6))
            ph=BoxLayout(orientation="horizontal",size_hint_y=None,height=rq(28))
            ph.add_widget(L(f"{i+1}교시",bfs=15,bold=True,col="pri",
                             size_hint_x=None,width=rp(70)))
            cur_lbl=L(f"선택:  {cur}" if cur else "과목을 선택하세요",
                       bfs=13,bold=True,col="t1" if cur else "t3")
            ph.add_widget(cur_lbl); pc.add_widget(ph)
            sg=GridLayout(cols=n_cols,size_hint_y=None,height=chip_h,spacing=rp(5))
            cm={}
            def make_sel(idx,val,chip_map,lbl_ref):
                def _sel(b_):
                    st.ss[idx]=val
                    for cc in chip_map.values():
                        cc.background_color=C["surf2"]; cc.color=C["t2"]
                    b_.background_color=C["pri"]; b_.color=C["white"]
                    lbl_ref.text=f"선택:  {val}"; lbl_ref.color=C["t1"]
                return _sel
            for s in SUBJECTS:
                c=Button(text=s,font_size=fs(13),bold=True,
                         background_normal="",
                         background_color=C["pri"] if cur==s else C["surf2"],
                         color=C["white"] if cur==s else C["t2"],
                         size_hint_x=1,size_hint_y=None,height=rq(44))
                if KF: c.font_name=KF
                c.bind(on_press=make_sel(i,s,cm,cur_lbl))
                sg.add_widget(c); cm[s]=c
            pc.add_widget(sg); b.add_widget(pc)
        b.add_widget(Widget(size_hint_y=None,height=rq(24)))
        sv.add_widget(b); self._tbody.add_widget(sv)

    # ══════════════════════════════════════════════════════════════
    #  [버그 수정] _t_notice
    #  원인 1: Button() 에 bold=True 키워드가 중복 전달되어 SyntaxError
    #           → Btn() 헬퍼 대신 Button() 직접 생성 시 bold 중복 제거
    #  원인 2: on_touch_down 람다에서 튜플 (setattr, setattr) 반환 구문이
    #           Kivy 이벤트 핸들러와 충돌하여 앱 강제 종료
    #           → _on_notice_ti_touch() 메서드로 분리
    # ══════════════════════════════════════════════════════════════
    def _t_notice(self):
        sv=ScrollView(do_scroll_x=False)
        b=BoxLayout(orientation="vertical",size_hint_y=None,spacing=rq(7),padding=rp(12))
        b.bind(minimum_height=b.setter("height"))
        b.add_widget(SecHdr("표시할 항목 체크"))

        for i,txt in enumerate(NOTICES):
            on=i in st.sn
            row=Card(bg="pri_l" if on else "surf",r=7,orientation="horizontal",
                     size_hint_y=None,height=rq(52),padding=rp(10),spacing=rp(8))
            row.add_widget(L(txt,bfs=13,bold=True,col="pri" if on else "t2"))

            # ── 수정: bold=True 중복 제거, size_hint 충돌 방지 ──
            chk=Button(
                text="✓" if on else " ",
                font_size=fs(14),
                bold=True,
                background_normal="",
                background_color=C["pri"] if on else C["surf2"],
                color=C["white"] if on else C["t3"],
                size_hint=(None, None),
                width=rp(36),
                height=rq(36)
            )
            if KF: chk.font_name=KF

            def _tog(b_, idx=i, r=row, c=chk):
                if idx in st.sn:
                    st.sn.remove(idx)
                else:
                    st.sn.append(idx)
                on2 = idx in st.sn
                r._c.rgba = C["pri_l"] if on2 else C["surf"]
                c.background_color = C["pri"] if on2 else C["surf2"]
                c.color = C["white"] if on2 else C["t3"]
                c.text = "✓" if on2 else " "

            chk.bind(on_press=_tog)
            row.add_widget(chk)
            b.add_widget(row)

        b.add_widget(Div())
        b.add_widget(SecHdr("추가 유의사항"))

        # ── 수정: readonly TextInput + 터치 이벤트를 메서드로 분리 ──
        self._notice_ti = TextInput(
            text=st.sx,
            hint_text="터치하여 입력...",
            multiline=True,
            font_size=fs(13),
            readonly=True,
            size_hint_y=None,
            height=rq(80),
            background_color=C["surf"],
            foreground_color=C["t1"]
        )
        if KF: self._notice_ti.font_name=KF
        self._notice_ti.bind(on_touch_down=self._on_notice_ti_touch)

        b.add_widget(self._notice_ti)
        b.add_widget(Widget(size_hint_y=None,height=rq(24)))
        sv.add_widget(b)
        self._tbody.add_widget(sv)

    def _on_notice_ti_touch(self, widget, touch):
        """유의사항 TextInput 터치 처리 — 람다 분리로 크래시 방지"""
        if not widget.collide_point(*touch.pos):
            return False
        def _done(v):
            st.sx = v
            widget.text = v
        show_kor_keyboard(widget.text, title="추가 유의사항 입력", on_done=_done)
        return True  # 이벤트 소비 (버블링 차단)

    # ══════════════════════════════════════════════════════════════
    #  [버그 수정] _t_absent
    #  원인 1: TextInput(bold=True) → TextInput 은 bold 인자 미지원
    #           → bold 인자 제거
    #  원인 2: on_touch_down 람다에서 튜플 반환 구문이 크래시 유발
    #           → _on_name_ti_touch() 메서드로 분리
    # ══════════════════════════════════════════════════════════════
    def _t_absent(self):
        sv=ScrollView(do_scroll_x=False)
        b=BoxLayout(orientation="vertical",size_hint_y=None,spacing=rq(8),padding=rp(12))
        b.bind(minimum_height=b.setter("height"))
        b.add_widget(SecHdr("결시자 추가"))
        ATYPES=["질병결시","미인정결시","출석인정결시","기타결시"]
        self._atype=[ATYPES[0]]
        type_row=BoxLayout(orientation="horizontal",size_hint_y=None,height=rq(42),spacing=rp(6))
        type_row.add_widget(L("결시 종류:",bfs=13,bold=True,col="t2",
                               size_hint_x=None,width=rp(76)))
        tchips=[]
        def mk_tsel(v,chips):
            def _s(b_):
                self._atype[0]=v
                for c in chips:
                    c.background_color=C["pri"] if c.text==v else C["surf2"]
                    c.color=C["white"] if c.text==v else C["t2"]
            return _s
        for t in ATYPES:
            c=Button(text=t,font_size=fs(13),bold=True,background_normal="",
                     background_color=C["pri"] if t==self._atype[0] else C["surf2"],
                     color=C["white"] if t==self._atype[0] else C["t2"],
                     size_hint=(None,None),
                     width=rp(max(60,len(t)*14+16)),
                     height=rq(38))
            if KF: c.font_name=KF
            tchips.append(c); type_row.add_widget(c)
        for c in tchips: c.bind(on_press=mk_tsel(c.text,tchips))
        b.add_widget(type_row)
        b.add_widget(SecHdr("번호 선택"))
        self._sel_num=[None]
        sel_lbl=L("번호를 선택하세요",bfs=13,bold=True,col="t3",size_hint_y=None,height=rq(28))
        b.add_widget(sel_lbl)
        total=st.st if st.st else 30
        num_opts=[str(n) for n in range(1,total+1)]
        used_nums={a.get("num") for a in st.absent}
        cols_n=10
        n_rows_n=-(-len(num_opts)//cols_n)
        grid_h=rq(42)*n_rows_n+rp(4)*(n_rows_n-1)
        num_grid=GridLayout(cols=cols_n,size_hint=(1,None),height=grid_h,spacing=rp(4))
        num_chips={}
        def make_num_sel(v,chips,lbl):
            def _s(b_):
                self._sel_num[0]=v
                for nv,nc in chips.items():
                    nc.background_color=C["dang"] if nv in used_nums else C["surf2"]
                    nc.color=C["white"] if nv in used_nums else C["t2"]
                b_.background_color=C["pri"]; b_.color=C["white"]
                lbl.text=f"선택: {v}번"; lbl.color=C["pri"]
            return _s
        for n in num_opts:
            already=(n in used_nums)
            c=Button(text=n,font_size=fs(13),bold=True,background_normal="",
                     background_color=C["dang"] if already else C["surf2"],
                     color=C["white"] if already else C["t2"],
                     size_hint_x=1,size_hint_y=None,height=rq(42))
            if KF: c.font_name=KF
            c.bind(on_press=make_num_sel(n,num_chips,sel_lbl))
            num_chips[n]=c; num_grid.add_widget(c)
        b.add_widget(num_grid); b.add_widget(Div())
        b.add_widget(SecHdr("이름 입력"))
        nm_row=BoxLayout(orientation="horizontal",size_hint_y=None,height=rq(48),spacing=rp(8))

        # ── 수정: TextInput 에서 bold 인자 제거, 터치 이벤트 메서드 분리 ──
        self._nm = TextInput(
            hint_text="이름 (터치하여 입력)",
            multiline=False,
            font_size=fs(14),
            readonly=True,
            background_color=C["surf"],
            foreground_color=C["t1"]
        )
        if KF: self._nm.font_name=KF
        self._nm.bind(on_touch_down=self._on_name_ti_touch)

        self._ab=BoxLayout(orientation="vertical",size_hint_y=None,spacing=rq(3))
        self._ab.bind(minimum_height=self._ab.setter("height"))

        def add(*_):
            num=self._sel_num[0]; name=self._nm.text.strip()
            if not num: return
            if any(a.get("num")==num for a in st.absent): return
            st.absent.append({"num":num,"name":name,"type":self._atype[0]})
            self._sel_num[0]=None; self._nm.text=""
            sel_lbl.text="번호를 선택하세요"; sel_lbl.color=C["t3"]
            if num in num_chips:
                num_chips[num].background_color=C["dang"]
                num_chips[num].color=C["white"]
                used_nums.add(num)
            self._draw_ab()

        nm_row.add_widget(self._nm)
        nm_row.add_widget(Btn("추가",bg="pri",fg="white",bfs=14,wd=86,ht=44,cb=add))
        b.add_widget(nm_row); b.add_widget(Div())
        b.add_widget(SecHdr("결시자 목록"))
        self._draw_ab(); b.add_widget(self._ab)
        b.add_widget(Widget(size_hint_y=None,height=rq(24)))
        sv.add_widget(b); self._tbody.add_widget(sv)

    def _on_name_ti_touch(self, widget, touch):
        """이름 TextInput 터치 처리 — 람다 분리로 크래시 방지"""
        if not widget.collide_point(*touch.pos):
            return False
        show_kor_keyboard(widget.text, title="이름 입력",
                          on_done=lambda v: setattr(widget, "text", v))
        return True

    def _draw_ab(self):
        self._ab.clear_widgets()
        if not st.absent:
            self._ab.add_widget(L("결시자 없음",bfs=14,bold=True,col="t3",ha="center",
                                   size_hint_y=None,height=rq(36))); return
        tc={"질병결시":C["pri"],"미인정결시":C["warn"],"출석인정결시":C["ok"],"기타결시":C["t3"]}
        for idx,a in enumerate(list(st.absent)):
            bgc=h2r("FFF5F5") if idx%2==0 else h2r("FEE2E2")
            row=Card(bg="surf",r=4,orientation="horizontal",
                     size_hint_y=None,height=rq(40),padding=(rp(6),0),spacing=rp(5))
            row.recolor(bgc)
            row.add_widget(L(f"{a.get('num','')}번",bfs=14,bold=True,col="dang",
                              ha="center",size_hint_x=None,width=rp(68)))
            row.add_widget(L(a.get("name","-"),bfs=14,bold=True,col="t1"))
            row.add_widget(L(f"[{a.get('type','질병결시')}]",bfs=13,bold=True,
                              col=tc.get(a.get("type","기타결시"),C["t3"]),ha="center",
                              size_hint_x=None,width=rp(68)))
            db=Button(text="✕",size_hint=(None,None),width=rp(34),height=rq(34),
                      background_normal="",background_color=bgc,
                      color=C["dang"],font_size=fs(13),bold=True)
            if KF: db.font_name=KF
            db.bind(on_press=lambda b_,i=idx:self._del(i))
            row.add_widget(db); self._ab.add_widget(row)

    def _del(self,idx): st.absent.pop(idx); self._draw_ab()

    def _apply(self, *_):
        global _notified; _notified.clear()
        safe = [s if s else "" for s in st.ss[:N]]
        st.sched = make_sched(safe) if any(safe) else []
        self._dash.refresh()
        self.dismiss()


class SM(ScreenManager):
    def go_settings(self):
        dash = self.get_screen("dash")
        popup = SettingsPopup(dash_ref=dash)
        popup.open()


class ExamApp(App):
    def build(self):
        Window.clearcolor=(.91,.93,1.0,1)
        sm=SM()
        sm.add_widget(DashScreen(name="dash"))
        return sm

    def on_start(self):
        def _late_init(dt):
            _init_scale()
            if IS_ANDROID:
                try:
                    from android.runnable import run_on_ui_thread
                    from jnius import autoclass
                    View = autoclass("android.view.View")
                    activity = autoclass("org.kivy.android.PythonActivity").mActivity
                    @run_on_ui_thread
                    def _hide():
                        flags = (View.SYSTEM_UI_FLAG_FULLSCREEN |
                                 View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
                                 View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY)
                        activity.getWindow().getDecorView().setSystemUiVisibility(flags)
                    _hide()
                except: pass
            else:
                Window.maximize()
            Clock.schedule_once(lambda dt2: (
                _init_scale(),
                self.root.get_screen("dash")._build()
            ), 0.2)
        Clock.schedule_once(_late_init, 0.1)

    def get_application_name(self): return "시험도우미"
    def on_pause(self): return True
    def on_resume(self): pass

if __name__ == "__main__":
    ExamApp().run()