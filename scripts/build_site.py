# -*- coding: utf-8 -*-
"""Writes the site-owned pages of this public repository: the shared top (one band per work) and one page per
product; the Apps and Games lists too once LIST_PAGES is on. Standard library only; run from the repository root:

    python3 scripts/build_site.py

The words, products and languages live in the tables below; edit them, rerun, and commit the HTML it writes.
It never writes or reads the mirrored privacy-policy / support pages (their canonical copies live in each app's
repository, see README.md). Styles are hand-written in assets/*.css."""
import html
import os
import posixpath

BASE_URL = "https://2jtxggd-tech.github.io/"   # used only for canonical and hreflang links
YEAR = "2026"
CONTACT = "utapps.support@gmail.com"           # the shared support address (NineClip, Cat Reversi)

# The brand (trade name) is UT Studio, the user's decision on 2026-12-07 for all apps and games. It is not the App
# Store seller: the seller is the individual developer of the Apple account. With None, pages show the plain words
# "アプリとゲーム / Apps and games" where a name would go and print no copyright holder. Set it here only.
BRAND = {"ja": "UT Studio", "en": "UT Studio", "zh-Hant": "UT Studio", "ko": "UT Studio"}

# The Apps and Games list pages. Off while the top shows every work; each product keeps its `division` either way.
# Turn on when the top no longer holds them all: the lists, their header and footer links and the "back" links return.
LIST_PAGES = False

LANG_LABEL = {"ja": "日本語", "en": "English", "zh-Hant": "繁體中文", "ko": "한국어"}
SITE_LANGS = ["ja", "en"]   # the top and the two lists; a product may have more (its own `langs`)

# Words of the site's frame. Languages without a key fall back to English.
W = {
    "ja": dict(
        skip="本文へ移動", site_nav="サイト", lang_nav="言語", top="トップ",
        contact_h="お問い合わせ",
        contact_p="作品についてのご質問や不具合は、各作品のサポートページか、次の共通の窓口へお送りください。",
        contact_note="Arrow Scroller は、サポートページにある専用の窓口でも受け付けています。",
        top_title="アプリとゲーム",
        # The top's headline, in phrases: a line may break between two phrases but not inside one.
        top_h=["iPad と Mac で使うアプリと、", "ゆっくり遊べるゲームを", "作っています。"],
        top_sub="個人で開発している作品を、このページにまとめています。",
        other_works="ほかの作品を見る",
        apps_lead="仕事や読書の手間を、少しだけ減らすアプリです。",
        games_lead="ひとりでも、となりの誰かとでも遊べるゲームです。",
        apps_title="Apps", apps_desc="iPad と Mac のアプリの一覧です。",
        games_title="Games", games_desc="iPhone と iPad のゲームの一覧です。",
        games_more="新しい作品は、できしだいここに並べます。",
        details="詳しく見る", store="App Store で見る", support="サポート", privacy="プライバシーポリシー",
        support_en="サポート(英語)", privacy_en="プライバシーポリシー(英語)",
        platform="対応", data="データ", get="入手", status="状況", languages="言語",
        features_h="できること", privacy_h="プライバシー", links_h="サポートと規約", price_h="料金",
        lang_h="対応する言語", back_apps="Apps の一覧へ戻る", back_games="Games の一覧へ戻る",
        nf_title="ページが見つかりません", nf_p="URL が変わったか、ページがなくなった可能性があります。",
        nf_link="トップへ",
    ),
    "en": dict(
        skip="Skip to content", site_nav="Site", lang_nav="Language", top="Home",
        contact_h="Contact",
        contact_p="For questions or problems with any product, use its support page or write to the shared address below.",
        contact_note="Arrow Scroller also has its own address on its support page.",
        top_title="Apps and games",
        top_h=["Small apps for iPad and Mac,", "and games to play", "at your own pace."],
        top_sub="Made by one independent developer. Everything is on this page.",
        other_works="See the other apps and games",
        apps_lead="Apps that take a little effort out of work and reading.",
        games_lead="Games to play on your own or with someone next to you.",
        apps_title="Apps", apps_desc="Apps for iPad and Mac.",
        games_title="Games", games_desc="Games for iPhone and iPad.",
        games_more="New games will appear here when they are ready.",
        details="Details", store="View on the App Store", support="Support", privacy="Privacy Policy",
        support_en="Support", privacy_en="Privacy Policy",
        platform="Runs on", data="Data", get="Get it", status="Status", languages="Languages",
        features_h="What it does", privacy_h="Privacy", links_h="Support and policies", price_h="Price",
        lang_h="Languages", back_apps="Back to all apps", back_games="Back to all games",
        nf_title="Page not found", nf_p="The address may have changed, or the page may no longer exist.",
        nf_link="Go to the home page",
    ),
    "zh-Hant": dict(
        skip="跳到主要內容", site_nav="網站", lang_nav="語言", top="首頁",
        contact_h="聯絡方式",
        contact_p="對作品有任何疑問或問題，請透過各作品的支援頁面，或寄信到以下的共用信箱。",
        details="詳細資訊", store="在 App Store 查看", support="支援", privacy="隱私權政策",
        features_h="特色", links_h="支援與政策", price_h="價格", lang_h="支援的語言", status="狀態",
        back_games="回到遊戲列表", other_works="查看其他作品",
    ),
    "ko": dict(
        skip="본문으로 건너뛰기", site_nav="사이트", lang_nav="언어", top="홈",
        contact_h="문의",
        contact_p="작품에 관한 질문이나 문제는 각 작품의 지원 페이지 또는 아래 공용 주소로 보내 주세요.",
        details="자세히 보기", store="App Store에서 보기", support="지원", privacy="개인정보 처리방침",
        features_h="특징", links_h="지원과 정책", price_h="가격", lang_h="지원 언어", status="상태",
        back_games="게임 목록으로 돌아가기", other_works="다른 작품 보기",
    ),
}


def w(lang, key):
    return W.get(lang, {}).get(key) or W["en"][key]


# One entry per product, newest first: the top shows one band per entry, in this order. List only works that are
# released or about to be; no roadmap. `division` files it under Apps or Games (kept on every page as a class, and
# used by the list pages when LIST_PAGES is on); `langs` are the languages of its own page; `privacy` / `support`
# map each language to the mirrored page (a path from the site root); `store` is the page where people get it,
# None until it is on sale, and `store_label` ({lang: words}) replaces "View on the App Store" for another store.
# A work's own colors are the `.tone-<slug>` block in assets/site.css; without one it wears its division's colors.
# Words come from each app's store metadata or its own repository.
PRODUCTS = [
    dict(
        slug="nekoreversi", division="games", langs=["ja", "en", "zh-Hant", "ko"], icon="assets/icons/nekoreversi.png",
        icon_shape="ios", hero="board", store=None,
        privacy={"ja": "nekoreversi/privacy-policy.html", "en": "nekoreversi/en/privacy-policy.html",
                 "zh-Hant": "nekoreversi/zh-Hant/privacy-policy.html", "ko": "nekoreversi/ko/privacy-policy.html"},
        support={"ja": "nekoreversi/support.html", "en": "nekoreversi/en/support.html",
                 "zh-Hant": "nekoreversi/zh-Hant/support.html", "ko": "nekoreversi/ko/support.html"},
        name={"ja": "ねこのひだまりリバーシ", "en": "Sunbeam Cats: Reversi", "zh-Hant": "暖陽貓咪黑白棋", "ko": "햇살 고양이 리버시"},
        kind={"ja": "iPhone・iPad のリバーシゲーム", "en": "A reversi game for iPhone and iPad",
              "zh-Hant": "適用於 iPhone 與 iPad 的黑白棋遊戲", "ko": "iPhone·iPad용 리버시 게임"},
        tagline={"ja": "白猫と黒猫が、リビングで陣取り。", "en": "A white cat and a black cat claim the living room.",
                 "zh-Hant": "白貓與黑貓，在客廳裡搶地盤。", "ko": "흰 고양이와 검은 고양이의 거실 자리 다툼."},
        status={"ja": "App Store で配信の準備をしています。", "en": "Being prepared for the App Store.",
                "zh-Hant": "正在準備於 App Store 上架。", "ko": "App Store 출시를 준비하고 있어요."},
        summary={
            "ja": "白猫と黒猫がリビングで陣取りをする、6×6 のリバーシゲームです。CPU との対戦と、1 台を交代で使うふたり対戦ができます。",
            "en": "Sunbeam Cats: Reversi is a 6×6 reversi game in which a white cat and a black cat claim a living room. You can "
                  "play against the CPU, or with two players taking turns on one device.",
            "zh-Hant": "暖陽貓咪黑白棋是一款 6×6 的黑白棋遊戲，白貓與黑貓在客廳裡搶地盤。可以與 CPU 對戰，也可以兩人輪流使用同一部裝置對戰。",
            "ko": "햇살 고양이 리버시는 흰 고양이와 검은 고양이가 거실에서 자리를 차지하는 6×6 리버시 게임입니다. CPU와 대전하거나, "
                  "기기 한 대를 번갈아 쓰며 둘이서 할 수 있어요."},
        features={
            "ja": ["6×6 の盤で遊ぶリバーシ。先におくのは黒猫です。", "CPU の強さは「はじめて」から「とてもむずかしい」までの 5 段階。",
                   "ふたりで遊ぶときは 1 台を交代で。向かい合って遊べる「対面」表示もあります。",
                   "各陣営 1 回だけ使える「またたび」で、空いた角に置いたり、相手の角を 1 匹うばったり。「またたび なし」も選べます。",
                   "うちの子の写真を駒にできます。写真から切りぬいた駒は、端末の中だけに保存します。",
                   "アカウント登録なし。インターネットにつながなくても遊べます。"],
            "en": ["Reversi on a 6×6 board. The black cat moves first.", "Five CPU levels, from Beginner to Expert.",
                   "Two players take turns on one device. The Face to Face view turns the far side toward the other player.",
                   "Catnip, once per side: take an empty corner, or take one of your opponent's corners. You can also "
                   "play with Catnip off.",
                   "Turn a photo of your pet into a piece. Cut-outs stay on your device.",
                   "No account. No internet connection needed."],
            "zh-Hant": ["在 6×6 的棋盤上對弈，黑貓先下。", "電腦有 5 種難度，從「入門」到「非常困難」。",
                        "雙人對戰時輪流使用同一部裝置，也可以切換成「面對面」顯示。",
                        "每方可使用一次「木天蓼」：放在空的角落，或奪走對方的一個角落。也可以關閉木天蓼。",
                        "可以把自家寵物的照片做成棋子。去背後的棋子只儲存在裝置中。",
                        "不需註冊帳號，不連網也能玩。"],
            "ko": ["6×6 판에서 두는 리버시. 검은 고양이가 먼저 놓아요.", "CPU 난이도는 '입문'부터 '매우 어려움'까지 5단계예요.",
                   "둘이 하기는 기기 한 대를 번갈아 써요. '마주 보기' 표시로 마주 앉아서도 즐길 수 있어요.",
                   "진영마다 한 번 쓸 수 있는 '캣닢'으로 빈 모서리에 놓거나 상대의 모서리 하나를 빼앗아요. 캣닢 없이도 할 수 있어요.",
                   "우리 집 반려동물 사진으로 말을 만들 수 있어요. 오려 낸 말은 기기 안에만 저장돼요.",
                   "계정 등록 없음. 인터넷 연결 없이도 즐길 수 있어요."]},
        price={
            "ja": "本体は無料です。ひとりで遊んだあと、ときどき広告が出ます(対局中とふたりで遊ぶときは出ません)。写真駒は"
                  "1 個無料です。1 回だけの購入「広告なし＋写真駒・複数保存」で、広告が出なくなり、写真駒を 20 個まで保存できます"
                  "(月ごとの支払いはありません)。",
            "en": "Free to play. After One Player games an ad may appear now and then (never during play or in Two "
                  "Players). One photo piece is free. A one-time purchase, \"No Ads + More Photo Pieces\", removes ads and "
                  "lets you save up to 20 photo pieces (no subscription).",
            "zh-Hant": "遊戲本體免費。單人遊玩後偶爾會出現廣告（對局中與雙人對戰時不會出現）。照片棋子可免費保存 1 個。一次性購買「移除廣告＋更多照片棋子」即可不再顯示廣告，並可儲存最多 20 個照片棋子（沒有月費）。",
            "ko": "기본 무료예요. 혼자 하기를 마친 뒤 가끔 광고가 나와요(게임 중과 둘이 하기에서는 나오지 않아요). 사진 말은 "
                  "1개까지 무료예요. 한 번만 구매하는 '광고 제거 + 사진 말 추가 저장'으로 광고가 나오지 않고, 사진 말을 20개까지 저장할 수 "
                  "있어요(월 결제는 없어요)."},
        facts={
            "ja": [("platform", "iPhone・iPad"), ("languages", "日本語、English、繁體中文、한국어")],
            "en": [("platform", "iPhone and iPad"), ("languages", "日本語, English, 繁體中文, 한국어")],
            "zh-Hant": [], "ko": []},
    ),
    dict(
        slug="nineclip", division="apps", langs=["ja", "en"], icon="assets/icons/nineclip.png",
        icon_shape="mac", hero="slots", store="https://apps.apple.com/app/id6806150992",
        privacy={"ja": "nineclip/privacy-policy.html", "en": "nineclip/en/privacy-policy.html"},
        support={"ja": "nineclip/support.html", "en": "nineclip/en/support.html"},
        name={"ja": "NineClip", "en": "NineClip"},
        kind={"ja": "Mac のメニューバーアプリ", "en": "Menu bar app for Mac"},
        tagline={"ja": "定型文・スニペットをすばやくコピー", "en": "Text Snippets in Your Menu Bar"},   # store subtitles
        summary={
            "ja": "よく使う文章を Mac のメニューバーからすばやく呼び出し、クリップボードへコピーできる定型文管理アプリです。",
            "en": "NineClip is a text snippet manager that lets you quickly retrieve frequently used text from the "
                  "Mac menu bar and copy it to the clipboard."},
        features={
            "ja": ["メニューバーから定型文を検索してコピー", "9 つの固定スロットと追加スロット", "グループ、タグ、メモで整理",
                   "Today Palette と最近使った項目", "グローバルショートカット", "定型文の読み込み、書き出し、バックアップ、復元"],
            "en": ["Search for and copy snippets from the menu bar", "Nine fixed slots and additional slots",
                   "Organize snippets with groups, tags, and notes", "Today Palette and recently used items",
                   "Global keyboard shortcut", "Import, export, back up, and restore snippets"]},
        facts={
            "ja": [("platform", "Mac(メニューバー)"), ("data", "定型文は Mac の中に保存"), ("get", "Mac App Store")],
            "en": [("platform", "Mac (menu bar)"), ("data", "Snippets stay on your Mac"), ("get", "Mac App Store")]},
        privacy_note={
            "ja": "アカウント登録や広告、アクセス解析はなく、定型文を外部サーバへ送信しません。コピー専用で、ほかのアプリへ"
                  "自動で貼り付けることはありません。",
            "en": "No account, ads or analytics. Your snippets are never sent to external servers. NineClip only copies "
                  "to the clipboard and never pastes into other apps by itself."},
        # Example labels for the drawing of nine slots only (not from the app); the drawing is hidden from screen readers.
        slots={"ja": ["あいさつ", "住所", "署名", "お礼", "日程", "URL", "確認", "メモ", "定型"],
               "en": ["Greeting", "Address", "Signature", "Thanks", "Schedule", "Link", "Confirm", "Note", "Reply"]},
    ),
    dict(
        slug="arrowscroller", division="apps", langs=["ja", "en"], icon="assets/icons/arrowscroller.png",
        icon_shape="ios", hero="panel", store="https://apps.apple.com/app/id6789838735",
        privacy={"ja": "privacy-policy.html", "en": "privacy-policy.html"},
        support={"ja": "support.html", "en": "support.html"}, policy_lang="en",
        name={"ja": "Arrow Scroller", "en": "Arrow Scroller"},
        kind={"ja": "iPad の Safari 拡張機能", "en": "Safari extension for iPad"},
        tagline={"ja": "長文ページのスクロール補助", "en": "Tap-friendly page scrolling"},
        summary={
            "ja": "iPad の Safari で長い記事や資料、ヘルプページを読むときのスクロール補助です。ページ上の小さな▲■▼パネルを"
                  "タップして、読みやすい量だけ上下に移動できます。",
            "en": "Arrow Scroller is an iPad Safari extension for reading long pages with fewer hand movements. "
                  "Tap the small ▲ / ■ / ▼ panel to move through an article at a comfortable pace."},
        features={
            "ja": ["▲▼で上下にスクロール、■で止める", "速度は 4 段階。上と下で別の速度にできる",
                   "▲を上へ、▼を下へ引いて離すと自動スクロール。■で止める", "パネルの位置はドラッグで動かし、端末に保存",
                   "シルバー、ダーク、ワイン、ウッド、ブリックの 5 つのテーマ"],
            "en": ["Move through long pages without reaching for the Safari scrollbar",
                   "Keep your reading position steady with small tap-based movements",
                   "Start and stop auto-scroll when you want a continuous pace",
                   "Choose from simple panel themes for light or dark reading pages",
                   "Keep settings such as position, theme, and speed on your device"]},
        facts={
            "ja": [("platform", "iPad の Safari"), ("data", "設定は端末の中に保存"), ("get", "App Store")],
            "en": [("platform", "Safari on iPad"), ("data", "Settings stay on your device"), ("get", "App Store")]},
        privacy_note={
            "ja": "アカウント登録は不要で、広告・解析・トラッキングの SDK はありません。閲覧中の URL、ページの内容、"
                  "閲覧履歴を開発者へ送ることはありません。",
            "en": "No account is required, and there are no ads, analytics or tracking SDKs. The URLs, page content "
                  "and browsing history you read are not sent to the developer."},
    ),
]

DIVISIONS = ["apps", "games"]


# ---------------------------------------------------------------- paths and links

def page_path(kind, lang, slug=None):
    base = {"top": "", "apps": "apps/", "games": "games/"}.get(kind, (slug or "") + "/")
    first = SITE_LANGS[0] if kind in ("top", "apps", "games") else product(slug)["langs"][0]
    return base + ("" if lang == first else lang + "/") + "index.html"


def langs_of(kind, slug=None):
    return SITE_LANGS if kind in ("top", "apps", "games") else product(slug)["langs"]


def pick_lang(kind, lang, slug=None):
    """The language a link to another page uses: the same one if that page has it, else English, else Japanese."""
    have = langs_of(kind, slug)
    return lang if lang in have else ("en" if "en" in have else have[0])


def product(slug):
    return next(p for p in PRODUCTS if p["slug"] == slug)


def rel(from_page, to_path):
    """A relative link from one page to a path from the site root; index pages become their folder."""
    target = to_path[:-len("index.html")] if to_path.endswith("index.html") else to_path
    r = posixpath.relpath(target or ".", posixpath.dirname(from_page) or ".")
    if to_path.endswith("index.html"):
        r = "./" if r == "." else r + "/"
    return r


def link(from_page, kind, lang, slug=None):
    return rel(from_page, page_path(kind, pick_lang(kind, lang, slug), slug))


def e(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- shared frame

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='16' height='32' fill='%23155bd5'/%3E%3Crect x='16' width='16' height='32' fill='%238fa676'/%3E"
           "%3C/svg%3E")


def head(path, lang, title, desc, kind, slug, sheets):
    alts = "".join(f'  <link rel="alternate" hreflang="{l}" href="{BASE_URL}{rel_url(page_path(kind, l, slug))}">\n'
                   for l in langs_of(kind, slug))
    x_default = page_path(kind, "en" if "en" in langs_of(kind, slug) else langs_of(kind, slug)[0], slug)
    css = "".join(f'  <link rel="stylesheet" href="{rel(path, s)}">\n' for s in sheets)
    return (f'<!doctype html>\n<html lang="{lang}">\n<head>\n  <meta charset="utf-8">\n'
            f'  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'  <meta name="color-scheme" content="light dark">\n'
            f'  <title>{e(title)}</title>\n  <meta name="description" content="{e(desc)}">\n'
            f'  <link rel="canonical" href="{BASE_URL}{rel_url(path)}">\n{alts}'
            f'  <link rel="alternate" hreflang="x-default" href="{BASE_URL}{rel_url(x_default)}">\n'
            f'  <link rel="icon" href="{FAVICON}">\n{css}</head>\n')


def rel_url(path):
    return path[:-len("index.html")] if path.endswith("index.html") else path


def lang_switch(path, lang, kind, slug):
    items = []
    for l in langs_of(kind, slug):
        cur = ' aria-current="true"' if l == lang else ""
        items.append(f'<a href="{rel(path, page_path(kind, l, slug))}" hreflang="{l}" lang="{l}"{cur}>{LANG_LABEL[l]}</a>')
    return f'<nav class="langs" aria-label="{e(w(lang, "lang_nav"))}">' + "".join(items) + "</nav>"


def site_name(lang):
    """The words in the header's name position: the brand once chosen, until then the plain "Apps and games"."""
    return (BRAND or {}).get(lang) or w(lang, "top_title")


def body_class(division, slug=None):
    """A page wears its division's colors (theme-…), and a product page its own on top of them (tone-…)."""
    return ("theme-" + division if division else "theme-top") + (f" tone-{slug}" if slug else "")


def header(path, lang, kind, slug, division):
    sections = ""
    if LIST_PAGES:
        # "page" on the list a visitor is on; "true" on the list a product page belongs to.
        cur = lambda d: ' aria-current="page"' if kind == d else (' aria-current="true"' if division == d else "")
        sections = (f'    <nav class="sections" aria-label="{e(w(lang, "site_nav"))}">'
                    f'<a href="{link(path, "apps", lang)}"{cur("apps")}>Apps</a>'
                    f'<a href="{link(path, "games", lang)}"{cur("games")}>Games</a></nav>\n')
    here = ' aria-current="page"' if kind == "top" else ""
    return (f'<body class="{body_class(division, slug)}">\n'
            f'<a class="skip" href="#main">{e(w(lang, "skip"))}</a>\n'
            f'<header class="site-header">\n  <div class="bar">\n'
            f'    <a class="brand" href="{link(path, "top", lang)}"{here}>{e(site_name(lang))}</a>\n'
            f'{sections}    {lang_switch(path, lang, kind, slug)}\n  </div>\n</header>\n')


def footer(path, lang, division=None, kind=None):
    # The Arrow Scroller note belongs to the shared top and Apps; Games pages stay free of other products.
    note = W.get(lang, {}).get("contact_note") if division != "games" else None
    links = "" if kind == "top" else f'<a href="{link(path, "top", lang)}">{e(w(lang, "top"))}</a>'
    if LIST_PAGES:
        links += f'<a href="{link(path, "apps", lang)}">Apps</a><a href="{link(path, "games", lang)}">Games</a>'
    nav = f'    <nav class="footer-nav" aria-label="{e(w(lang, "site_nav"))}">{links}</nav>\n' if links else ""
    copy = f'    <p class="copy">&copy; {YEAR} {e(BRAND[lang])}</p>\n' if BRAND else ""
    return (f'<footer class="site-footer">\n  <div class="inner">\n'
            f'    <section class="contact" aria-labelledby="contact-h">\n'
            f'      <h2 id="contact-h">{e(w(lang, "contact_h"))}</h2>\n'
            f'      <p>{e(w(lang, "contact_p"))}</p>\n'
            f'      <p class="mail"><a href="mailto:{CONTACT}">{CONTACT}</a></p>\n'
            + (f'      <p class="note">{e(note)}</p>\n' if note else "") +
            f'    </section>\n{nav}{copy}  </div>\n</footer>\n</body>\n</html>\n')


# ---------------------------------------------------------------- drawings (decorative, hidden from assistive tech)

def board_svg(cls="board"):
    """A 6×6 board with the game's own drawn cats. The cat is Cat Reversi's RoundCat (NekoReversi/UI/RoundCat.swift,
    DESIGN.md VQ3-07) copied point for point into a 100 × 100 box: head, inner ears, eyes with two catchlights, nose and
    the "ω" mouth, in the same colors. Board colors follow the app's Theme.swift Palette."""
    cell, pad = 90, 30
    cells = []
    for r in range(6):
        for c in range(6):
            fill = "#879f6c" if (r + c) % 2 == 0 else "#809866"
            cells.append(f'<rect x="{pad + c * cell + 3}" y="{pad + r * cell + 3}" width="{cell - 6}" height="{cell - 6}" '
                         f'rx="10" fill="{fill}"/>')
    pieces = {(2, 2): "w", (3, 3): "w", (2, 4): "w", (4, 2): "w", (1, 1): "w",
              (2, 3): "b", (3, 2): "b", (1, 3): "b", (3, 4): "b", (4, 3): "b"}
    size = 74
    inset = (cell - size) / 2
    uses = "".join(f'<use href="#cat-{s}" x="{pad + c * cell + inset}" y="{pad + r * cell + inset}" '
                   f'width="{size}" height="{size}"/>' for (r, c), s in pieces.items())
    head = ("M50 19.8 Q43 20 37.1 23.3 Q30 15 20.5 11.5 Q18 9.5 16.5 13.5 Q11.5 22 9.5 42 Q4.5 50 3 61 "
            "C3 80 22 93 50 93 C78 93 97 80 97 61 Q95.5 50 90.5 42 Q88.5 22 83.5 13.5 Q82 9.5 79.5 11.5 "
            "Q70 15 62.9 23.3 Q57 20 50 19.8 Z")
    ears = ("M19.1 16.8 Q15 24 15 38.3 Q22 31 31.2 27 Q26 20 19.1 16.8 Z "
            "M80.9 16.8 Q85 24 85 38.3 Q78 31 68.8 27 Q74 20 80.9 16.8 Z")
    nose = ("M46.656 63.725 Q50 63.01 53.344 63.725 Q54.576 64.66 50.88 68.51 Q50 69.28 49.12 68.51 "
            "Q45.424 64.66 46.656 63.725 Z")
    mouth = "M38.8 70.6 Q44 81 50 70.4 Q56 81 61.2 70.6"

    def cat(s, top, bottom, outline, inner, nose_c, mouth_c, socket, pupil):
        eyes = ""
        for x in (29.1, 70.9):
            if pupil:   # the black cat: a cream rim around the white cat's dark eye
                eyes += (f'<ellipse cx="{x}" cy="57.5" rx="7.6" ry="10.15" fill="{socket}"/>'
                         f'<ellipse cx="{x}" cy="57.5" rx="6.08" ry="8.53" fill="{pupil}"/>')
            else:
                eyes += f'<ellipse cx="{x}" cy="57.5" rx="7.6" ry="10.15" fill="#342e34"/>'
            eyes += (f'<circle cx="{x + 2.0:.1f}" cy="53.7" r="2.55" fill="#fff"/>'
                     f'<circle cx="{x - 3.6:.1f}" cy="61.65" r="1.1" fill="#fff"/>')
        return (f'<linearGradient id="fur-{s}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
                f'<symbol id="cat-{s}" viewBox="0 0 100 100">'
                f'<path d="{head}" fill="#000" opacity=".14" transform="translate(0 2)"/>'
                f'<path d="{head}" fill="url(#fur-{s})" stroke="{outline}" stroke-width="3" stroke-linejoin="round"/>'
                f'<path d="{ears}" fill="{inner}"/>{eyes}<path d="{nose}" fill="{nose_c}"/>'
                f'<path d="{mouth}" fill="none" stroke="{mouth_c}" stroke-width="2.4" stroke-linecap="round" '
                f'stroke-linejoin="round"/></symbol>')

    defs = (cat("w", "#fffbef", "#f6efde", "#362f34", "#db9991", "#db9991", "#342e34", None, None)
            + cat("b", "#262328", "#121014", "#807668", "#986a72", "#e29b96", "#eed8b0", "#e9d4aa", "#342e34"))
    return (f'<svg class="{cls}" viewBox="0 0 600 600" aria-hidden="true" focusable="false">'
            f'<defs>{defs}</defs>'
            f'<rect x="6" y="14" width="588" height="586" rx="34" fill="#4c3422"/>'
            f'<rect x="0" y="0" width="600" height="590" rx="34" fill="#6e4e34"/>'
            f'<rect x="{pad - 6}" y="{pad - 6}" width="{cell * 6 + 12}" height="{cell * 6 + 12}" rx="18" fill="#5f4430"/>'
            + "".join(cells) + uses + "</svg>")


def panel_html():
    """Arrow Scroller's ▲ ■ ▼ panel over a page of text."""
    return ('<div class="hero-art panel-art" aria-hidden="true"><div class="page-lines"></div>'
            '<div class="scroll-panel"><span class="up">▲</span><span class="stop">■</span><span class="down">▼</span>'
            '</div></div>')


def slots_html(p, lang):
    labels = p["slots"].get(lang) or p["slots"]["en"]
    return ('<div class="hero-art slots-art" aria-hidden="true"><ol class="slots">'
            + "".join(f'<li><span class="n">{i + 1}</span>{e(t)}</li>' for i, t in enumerate(labels)) + "</ol></div>")


def icon(path, p, lang, size):
    return (f'<img class="app-icon {p["icon_shape"]}" src="{rel(path, p["icon"])}" width="{size}" height="{size}" '
            f'alt="" loading="lazy" decoding="async">')


def art_html(p, lang):
    """The work's one picture, drawn in code: the same on the top's band and on its own page."""
    if p["hero"] == "panel":
        return panel_html()
    if p["hero"] == "slots":
        return slots_html(p, lang)
    return f'<div class="rug">{board_svg()}</div>'


def store_label(p, lang):
    return (p.get("store_label") or {}).get(lang) or w(lang, "store")


def policy_links(path, p, lang):
    en_only = p.get("policy_lang") == "en" and lang != "en"
    sup = w(lang, "support_en" if en_only else "support")
    pri = w(lang, "privacy_en" if en_only else "privacy")
    out = ""
    if p.get("store"):
        out += f'<a class="store" href="{p["store"]}">{e(store_label(p, lang))}</a>'
    hl = ' hreflang="en"' if en_only else ""
    out += (f'<a href="{rel(path, p["support"][lang])}"{hl}>{e(sup)}</a>'
            f'<a href="{rel(path, p["privacy"][lang])}"{hl}>{e(pri)}</a>')
    return out


def facts_dl(p, lang):
    rows = p["facts"].get(lang) or []
    if not rows:
        return ""
    return '<dl class="facts">' + "".join(f"<div><dt>{e(w(lang, k))}</dt><dd>{e(v)}</dd></div>" for k, v in rows) + "</dl>"


# ---------------------------------------------------------------- pages

def top_page(lang):
    """One band per work, in PRODUCTS order. A band wears the work's own colors and shows its one picture; its
    division stays on it as a class and data-division, though the top does not sort by it."""
    path = page_path("top", lang)
    bands = ""
    for p in PRODUCTS:
        s, pl = p["slug"], pick_lang("product", lang, p["slug"])
        href = link(path, "product", lang, s)
        # Each band repeats the same link words, so a link's accessible name adds the work's name.
        actions = ""
        if p.get("store"):
            actions += (f'<a class="btn" id="g-{s}" aria-labelledby="g-{s} w-{s}" href="{p["store"]}">'
                        f'{e(store_label(p, pl))}</a>')
        actions += f'<a id="m-{s}" aria-labelledby="m-{s} w-{s}" href="{href}">{e(w(lang, "details"))}</a>'
        status = f'        <p class="status">{e(p["status"][pl])}</p>\n' if p.get("status") else ""
        bands += (f'  <article class="work {body_class(p["division"], s)}" data-division="{p["division"]}" '
                  f'aria-labelledby="w-{s}">\n    <div class="work-in">\n      <div class="work-text">\n'
                  f'        <div class="work-id">{icon(path, p, lang, 84)}<div>'
                  f'<h2 id="w-{s}"><a href="{href}">{e(p["name"][pl])}</a></h2>'
                  f'<p class="work-kind">{e(p["kind"][pl])}</p></div></div>\n'
                  f'        <p class="work-tagline">{e(p["tagline"][pl])}</p>\n{status}'
                  f'        <p class="work-actions">{actions}</p>\n      </div>\n'
                  f'      <a class="work-art" href="{href}" tabindex="-1" aria-hidden="true">{art_html(p, pl)}</a>\n'
                  f'    </div>\n  </article>\n')
    gap = "" if lang == "ja" else " "   # Japanese phrases join without a space
    phrases = gap.join(f'<span class="ph">{e(x)}</span>' for x in w(lang, "top_h"))
    body = (f'<main id="main" class="top">\n'
            f'  <div class="top-intro"><h1>{phrases}</h1><p>{e(w(lang, "top_sub"))}</p></div>\n{bands}</main>\n')
    comma = "、" if lang == "ja" else ", "
    title = f'{site_name(lang)} — {comma.join(p["name"][pick_lang("product", lang, p["slug"])] for p in PRODUCTS[:4])}'
    desc = gap.join(w(lang, "top_h"))
    return path, (head(path, lang, title, desc, "top", None, ["assets/site.css", "assets/apps.css", "assets/games.css"])
                  + header(path, lang, "top", None, None) + body + footer(path, lang, kind="top"))


def apps_page(lang):
    path = page_path("apps", lang)
    rows = ""
    for p in [p for p in PRODUCTS if p["division"] == "apps"]:
        rows += (f'    <article class="app-row" aria-labelledby="{p["slug"]}-h">\n'
                 f'      {icon(path, p, lang, 88)}\n'
                 f'      <div class="app-main">\n'
                 f'        <h2 id="{p["slug"]}-h"><a href="{link(path, "product", lang, p["slug"])}">{e(p["name"][lang])}</a></h2>\n'
                 f'        <p class="kind">{e(p["kind"][lang])}</p>\n'
                 f'        <p>{e(p["summary"][lang])}</p>\n'
                 f'        <p class="actions"><a href="{link(path, "product", lang, p["slug"])}">{e(w(lang, "details"))}</a>'
                 f'{policy_links(path, p, lang)}</p>\n'
                 f'      </div>\n      {facts_dl(p, lang)}\n    </article>\n')
    body = (f'<main id="main" class="apps-index">\n  <div class="page-head"><h1>Apps</h1>'
            f'<p class="lead">{e(w(lang, "apps_lead"))}</p></div>\n  <div class="app-rows">\n{rows}  </div>\n</main>\n')
    return path, (head(path, lang, f'Apps — {site_name(lang)}', w(lang, "apps_desc"), "apps", None,
                       ["assets/site.css", "assets/apps.css"]) + header(path, lang, "apps", None, "apps") + body
                  + footer(path, lang))


def games_page(lang):
    path = page_path("games", lang)
    cards = ""
    for p in [p for p in PRODUCTS if p["division"] == "games"]:
        pl = pick_lang("product", lang, p["slug"])
        cards += (f'    <article class="game-feature" aria-labelledby="{p["slug"]}-h">\n'
                  f'      <div class="rug">{board_svg()}</div>\n'
                  f'      <div class="game-text">\n'
                  f'        <p class="kind">{icon(path, p, lang, 48)}{e(p["kind"][pl])}</p>\n'
                  f'        <h2 id="{p["slug"]}-h"><a href="{link(path, "product", lang, p["slug"])}">{e(p["name"][pl])}</a></h2>\n'
                  f'        <p class="tagline">{e(p["tagline"][pl])}</p>\n'
                  f'        <p>{e(p["summary"][pl])}</p>\n'
                  + (f'        <p class="status">{e(p["status"][pl])}</p>\n' if p.get("status") else "") +
                  f'        <p class="actions"><a class="primary" href="{link(path, "product", lang, p["slug"])}">'
                  f'{e(w(lang, "details"))}</a></p>\n      </div>\n    </article>\n')
    body = (f'<main id="main" class="games-index">\n  <div class="page-head"><h1>Games</h1>'
            f'<p class="lead">{e(w(lang, "games_lead"))}</p></div>\n{cards}'
            f'  <p class="more">{e(w(lang, "games_more"))}</p>\n</main>\n')
    return path, (head(path, lang, f'Games — {site_name(lang)}', w(lang, "games_desc"), "games", None,
                       ["assets/site.css", "assets/games.css"]) + header(path, lang, "games", None, "games") + body
                  + footer(path, lang, "games"))


def product_page(p, lang):
    path = page_path("product", lang, p["slug"])
    d = p["division"]
    art = art_html(p, lang)
    feats = "".join(f"<li>{e(x)}</li>" for x in p["features"][lang])
    sections = f'<section aria-labelledby="f-h"><h2 id="f-h">{e(w(lang, "features_h"))}</h2><ul class="features">{feats}</ul></section>\n'
    if p.get("price"):
        sections += f'<section aria-labelledby="p-h"><h2 id="p-h">{e(w(lang, "price_h"))}</h2><p>{e(p["price"][lang])}</p></section>\n'
    if p.get("privacy_note"):
        sections += (f'<section aria-labelledby="pv-h"><h2 id="pv-h">{e(w(lang, "privacy_h"))}</h2>'
                     f'<p>{e(p["privacy_note"][lang])}</p></section>\n')
    sections += (f'<section aria-labelledby="l-h"><h2 id="l-h">{e(w(lang, "links_h"))}</h2>'
                 f'<p class="actions">{policy_links(path, p, lang)}</p></section>\n')
    status = f'<p class="status">{e(p["status"][lang])}</p>' if p.get("status") else ""
    # The way to get it sits in the first screen, before the facts; the same link stays with the policies below.
    get = (f'<p class="hero-actions"><a class="btn" href="{p["store"]}">{e(store_label(p, lang))}</a></p>'
           if p.get("store") else "")
    if LIST_PAGES:
        back = f'<a href="{link(path, d, lang)}">{e(w(lang, "back_games" if d == "games" else "back_apps"))}</a>'
    else:
        back = f'<a href="{link(path, "top", lang)}">{e(w(lang, "other_works"))}</a>'
    body = (f'<main id="main" class="product product-{p["slug"]}">\n'
            f'  <div class="product-hero">\n    <div class="product-id">\n'
            f'      {icon(path, p, lang, 96)}\n'
            f'      <p class="kind">{e(p["kind"][lang])}</p>\n'
            f'      <h1>{e(p["name"][lang])}</h1>\n      <p class="tagline">{e(p["tagline"][lang])}</p>\n'
            f'      <p class="summary">{e(p["summary"][lang])}</p>\n      {status}{get}\n'
            f'      {facts_dl(p, lang)}\n    </div>\n    {art}\n  </div>\n'
            f'  <div class="product-body">\n{sections}  </div>\n'
            f'  <p class="back">{back}</p>\n</main>\n')
    title = f'{p["name"][lang]} — {p["tagline"][lang]}'
    return path, (head(path, lang, title, p["summary"][lang], "product", p["slug"], ["assets/site.css", f"assets/{d}.css"])
                  + header(path, lang, "product", p["slug"], d) + body + footer(path, lang, d))


def not_found_page():
    # Served by GitHub Pages for any missing address, at any depth, so its links start from the site root.
    lang = "ja"
    return "404.html", (
        f'<!doctype html>\n<html lang="ja">\n<head>\n  <meta charset="utf-8">\n'
        f'  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'  <meta name="color-scheme" content="light dark">\n  <meta name="robots" content="noindex">\n'
        f'  <title>{e(w(lang, "nf_title"))}</title>\n  <link rel="icon" href="{FAVICON}">\n'
        f'  <link rel="stylesheet" href="/assets/site.css">\n</head>\n<body class="theme-top">\n'
        f'<main id="main" class="not-found">\n  <h1>{e(w("ja", "nf_title"))}</h1>\n  <p>{e(w("ja", "nf_p"))}</p>\n'
        f'  <p><a href="/">{e(w("ja", "nf_link"))}</a></p>\n'
        f'  <h2 lang="en">{e(w("en", "nf_title"))}</h2>\n  <p lang="en">{e(w("en", "nf_p"))}</p>\n'
        f'  <p lang="en"><a href="/en/">{e(w("en", "nf_link"))}</a></p>\n</main>\n</body>\n</html>\n')


def main():
    pages = [top_page(l) for l in SITE_LANGS]
    if LIST_PAGES:
        pages += [apps_page(l) for l in SITE_LANGS] + [games_page(l) for l in SITE_LANGS]
    else:
        # This script never deletes; a list page left from an earlier build would be published as it is.
        for stale in [page_path(d, l) for d in DIVISIONS for l in SITE_LANGS]:
            if os.path.exists(stale):
                print("note: LIST_PAGES is off but this page exists, remove it:", stale)
    pages += [product_page(p, l) for p in PRODUCTS for l in p["langs"]]
    pages.append(not_found_page())
    for path, text in pages:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote", path)


if __name__ == "__main__":
    main()
