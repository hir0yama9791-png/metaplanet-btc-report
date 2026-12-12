# メタプラネット BTC=20万ドル時の株価試算（2026-12-12時点データ）
BTC = 44_000            # 保有BTC（会社サイト表示。Superplanet按分は未反映）
FX = 160.0              # 円/ドル（円建てBTC約755万円÷約47,200ドル≒160で固定）
BTC_NOW = 47_200        # 現在のBTC価格(USD)
PX_NOW = 126            # 12/11終値
ISSUED = 1_364_282_624  # 発行済株式数（自己株含む）
TREASURY = 108_700_000  # 自社株買い累計(11月末)
OUT = ISSUED - TREASURY # 自己株を除く流通株数
OPT = 120_000_000       # 第10回新株予約権の残存潜在株式(行使価額10円、ほぼ無償)
CB_YEN, CB_CONV = 52e9, 339          # 転換社債 520億円/転換価額339円
MERC_YEN, MERC_SH, MERC_CONV = 23.61e9, 23.61e6, 1000  # MERCURY
NET_CLAIMS_NOW = None

nav_now = BTC*BTC_NOW*FX
mcap_now = OUT*PX_NOW
mnav_now = 0.57
claims = mnav_now*nav_now - mcap_now   # 現在のmNAV0.57から逆算した純債務等
print(f"現在NAV {nav_now/1e9:.0f}bn円 / 時価総額(自己株除く) {mcap_now/1e9:.0f}bn円 / 逆算した純債務等 {claims/1e9:.0f}bn円")
print(f"単純計算(希薄化なし・株価×4.2倍) = {PX_NOW*200_000/BTC_NOW:.0f}円\n")

def price(btc_usd, mnav, claims_base, dilute=True):
    nav = BTC*btc_usd*FX
    sh = OUT; cl = claims_base
    p = (mnav*nav - cl)/sh
    if dilute:
        sh += OPT
        p = (mnav*nav - cl)/sh
        for _ in range(20):               # 転換判定を収束計算
            sh2 = OUT+OPT; cl2 = claims_base
            if p > CB_CONV: sh2 += CB_YEN/CB_CONV; cl2 -= CB_YEN
            if p > MERC_CONV: sh2 += MERC_SH; cl2 -= MERC_YEN
            p = (mnav*nav - cl2)/sh2; sh = sh2
    return p, sh, nav

print("mNAV | 希薄化なし | 希薄化後(債務31bn) | 希薄化後(債務100bn) | 希薄化後株数(百万) | NAV/株(円)")
for m in (0.57, 0.8, 1.0, 1.5):
    p0,_,_ = price(200_000, m, claims, dilute=False)
    p1,sh,nav = price(200_000, m, claims)
    p2,_,_ = price(200_000, m, 100e9)
    print(f"{m:>4} | {p0:>8.0f} | {p1:>10.0f} | {p2:>10.0f} | {sh/1e6:>8.0f} | {nav/sh:>6.0f}")

print("\n--- 参考: BTC価格別（希薄化後・債務31bn, mNAV=1.0）")
for b in (47_200, 100_000, 150_000, 200_000, 300_000):
    p,_,_ = price(b, 1.0, claims); print(f"BTC {b:>7,}ドル -> {p:.0f}円")
