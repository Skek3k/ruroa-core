import urllib.request
import urllib.parse
import socket
import ssl
import json
import base64
import time
import re
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

GH = "".join(["https://", "raw.", "githubusercontent.com/"])
TG = "".join(["https://", "t.", "me/s/"])

GITHUB_SOURCES = [
    GH + "itsyebekhe/PSG/main/config.txt",
    GH + "itsyebekhe/PSG/main/subscriptions/xray/mix",
    GH + "shupolol/Free-configs/main/output/all_configs.txt",
    GH + "MatinGhanbari/v2ray-configs/main/subscriptions/v2ray/all_sub.txt",
    GH + "MatinGhanbari/v2ray-configs/main/subscriptions/filtered/subs/vless.txt",
    GH + "patterniha/Free-Configs/main/configs.txt",
    GH + "0xRadikal/Free-v2ray-Configs/main/verified/configs.txt",
    GH + "4n0nymou3/multi-proxy-config-fetcher/main/configs/proxy_configs_tested.txt",
    GH + "ShatakVPN/ConfigForge/main/configs/all.txt",
    GH + "SoliSpirit/v2ray-configs/main/all_configs.txt",
    GH + "ebrasha/free-v2ray-public-list/main/V2Ray-Config-By-EbraSha-All-Type.txt",
    GH + "Rayan-Config/C-Sub/main/configs/proxy.txt",
    GH + "hamedp-71/Sub_Checker_Creator/main/final.txt",
    GH + "Mahdi0024/ProxyCollector/master/sub/proxies.txt",
    GH + "roosterkid/openproxylist/main/V2RAY_RAW.txt",
    GH + "Delta-Kronecker/V2ray-Config/main/config/all_configs.txt",
    GH + "barry-far/V2ray-Config/main/Sub1.txt",
    GH + "barry-far/V2ray-Config/main/Sub2.txt",
    GH + "barry-far/V2ray-Config/main/Sub3.txt",
    GH + "barry-far/V2ray-Config/main/Sub4.txt",
    GH + "Epodonios/v2ray-configs/main/All_Configs_Sub.txt",
    GH + "Epodonios/v2ray-configs/main/Splitted-By-Protocol/vless.txt",
    GH + "mahdibland/V2RayAggregator/master/sub/sub_merge.txt",
    GH + "yebekhe/TVC/main/subscriptions/xray/normal/reality",
    GH + "peasoft/NoMoreWalls/master/list.txt",
    GH + "Pawdroid/Free-servers/main/sub",
    GH + "aiboboxx/v2rayfree/main/v2",
    GH + "soroushmirzaei/telegram-configs-collector/main/protocols/vless",
    GH + "soroushmirzaei/telegram-configs-collector/main/protocols/reality",
    GH + "Leon406/SubCrawler/main/sub/share/vless",
    GH + "ALIILAPRO/v2rayNG-Config/main/sub.txt",
    GH + "ts-sf/fly/main/v2",
    GH + "ermaozi/get_subscribe/main/subscribe/v2ray.txt",
    GH + "MrPooyaX/VpnsFucking/main/Shenzo.txt",
    GH + "ZywChannel/free/main/sub",
]

SEED_TG_CHANNELS = [
    "vless_keys", "free_v2ray_configs", "vless_vpn_free", "v2rayng_org",
    "v2ray_free_conf", "ConfigsHUB", "OutlineVpnOfficial", "vless_reality_free",
    "reality_configs", "V2rayCollector", "FreeV2rayVPN", "v2ray_configs_pool",
    "proxy_kafee", "vless_config", "prrofile_purple", "kafing_2",
    "outlinereleasedkey", "lockey_vpn", "nepo_v2ray", "manstervpn", "artemis_vpn_free"
]

BAD_KEYWORDS = [
    "russia", "🇷🇺", "belarus", "🇧🇾", "china", "🇨🇳",
    "iran", "🇮🇷", "ru-", "ir-", "cn-", "127.0.0.", "0.0.0.0",
    "192.168.", "10.0.", "timeweb", "selectel", "reg.ru", "moscow", "spb"
]

BAD_COUNTRIES = {"RU", "BY", "CN", "IR", "KP", "SY"}
PRIORITY_COUNTRIES = {"FI": 0, "EE": 1, "LV": 1, "LT": 1, "SE": 2, "DE": 3, "NL": 4, "PL": 5, "FR": 6, "GB": 7}
COUNTRY_FLAGS = {
    "FI": "🇫🇮 FI", "DE": "🇩🇪 DE", "NL": "🇳🇱 NL", "SE": "🇸🇪 SE",
    "EE": "🇪🇪 EE", "LV": "🇱🇻 LV", "LT": "🇱🇹 LT", "PL": "🇵🇱 PL",
    "FR": "🇫🇷 FR", "GB": "🇬🇧 UK", "US": "🇺🇸 US", "TR": "🇹🇷 TR",
    "JP": "🇯🇵 JP", "CA": "🇨🇦 CA", "CH": "🇨🇭 CH", "AT": "🇦🇹 AT"
}

BAD_SNI_TLDS = (".ru", ".su", ".by", ".ir", ".cn", ".rkn", ".local", ".test")
IGNORED_TG = {"s", "joinchat", "proxy", "socks", "iv", "addstickers", "share", "bot", "addlist", "boost"}

BAD_CHANNEL_SUBSTRINGS = (
    "crypto", "airdrop", "casino", "binance", "bybit", "okx", "wallet",
    "hamster", "notcoin", "blum", "poker", "slot", "1win", "admin",
    "support", "manager", "owner", "reklam", "donate", "invest", "trade",
    "porn", "nsfw", "feedback", "otzyv", "rabota", "vakans", "brawl",
    "cheat", "kino", "movie", "music", "meme", "humor", "sliv"
)
BAD_CHANNEL_TOKENS = re.compile(
    r"(?:^|_)(?:ton|btc|eth|usdt|bet|ads|sex|xxx|bot|chat|news|shop|store|market|sale|vip|ceo|help)(?:$|_)"
)

CHANNELS_FILE = "channels.txt"
CHANNELS_HEADER = "# RUROA_VERIFIED_V2"
POOL_FILE = "pool.txt"
SUB_FILE = "sub.txt"
MAX_CHANNELS = 1000
TG_BATCH_SIZE = 45
MAX_CANDIDATES_CHECK = 25
MAX_PING_MS = 2000


def decode_if_base64(text):
    clean = text.strip()
    if "vless://" in clean:
        return clean
    try:
        cleaned = re.sub(r"\s+", "", clean)
        padded = cleaned + "=" * ((4 - len(cleaned) % 4) % 4)
        decoded = base64.b64decode(padded).decode("utf-8", errors="ignore")
        if "://" in decoded:
            return decoded
    except Exception:
        pass
    return clean


def fetch_url_text(url, timeout=8):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""


def is_clean_channel_name(raw):
    raw = raw.strip().lstrip("@")
    raw = re.sub(r"^https?://t\.me/(?:s/)?", "", raw, flags=re.IGNORECASE)
    name = raw.split("/")[0].split("?")[0].strip()
    if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{4,31}", name):
        return None
    low = name.lower()
    if low in IGNORED_TG or low.endswith("bot"):
        return None
    if any(bad in low for bad in BAD_CHANNEL_SUBSTRINGS):
        return None
    if BAD_CHANNEL_TOKENS.search(low):
        return None
    return name


def load_channels():
    channels = []
    seen = set()

    use_existing = False
    if os.path.exists(CHANNELS_FILE):
        with open(CHANNELS_FILE, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.read().splitlines()
        if lines and lines[0].strip() == CHANNELS_HEADER:
            use_existing = True
            for line in lines[1:]:
                n = is_clean_channel_name(line)
                if n and n.lower() not in seen:
                    seen.add(n.lower())
                    channels.append(n)

    if not use_existing:
        for seed in SEED_TG_CHANNELS:
            n = is_clean_channel_name(seed)
            if n and n.lower() not in seen:
                seen.add(n.lower())
                channels.append(n)

    return channels[:MAX_CHANNELS]


def extract_tme_links(text):
    found = []
    for m in re.findall(r"https?://t\.me/(?:s/)?([a-zA-Z][a-zA-Z0-9_]{4,31})", text):
        n = is_clean_channel_name(m)
        if n:
            found.append(n)
    return found


def extract_curated_list_channels(text):
    found = []
    for m in re.findall(r"(?:https?://t\.me/(?:s/)?|@)([a-zA-Z][a-zA-Z0-9_]{4,31})", text):
        n = is_clean_channel_name(m)
        if n:
            found.append(n)
    for line in text.splitlines():
        n = is_clean_channel_name(line)
        if n:
            found.append(n)
    return found


def verify_channel_is_vpn(ch):
    time.sleep(0.25)
    html = fetch_url_text(TG + ch, timeout=8)
    if not html or "tgme_channel_info" not in html:
        return None
    found_keys = [
        k.replace("&amp;", "&").strip()
        for k in re.findall(r'vless://[^\s"<>\']+', html)
    ]
    if len(found_keys) < 2:
        return None
    return found_keys


def fetch_all_sources():
    keys = set()
    if os.path.exists(POOL_FILE):
        with open(POOL_FILE, "r", encoding="utf-8", errors="ignore") as f:
            for line in decode_if_base64(f.read()).splitlines():
                line = line.strip()
                if line.startswith("vless://"):
                    keys.add(line)

    with ThreadPoolExecutor(max_workers=20) as pool:
        for raw in pool.map(fetch_url_text, GITHUB_SOURCES):
            if not raw:
                continue
            for line in decode_if_base64(raw).splitlines():
                line = line.strip()
                if line.startswith("vless://"):
                    keys.add(line)

    channels = load_channels()
    known_lower = {c.lower() for c in channels}
    candidate_queue = []
    cand_lower = set()

    def queue_candidate(ch):
        low = ch.lower()
        if low not in known_lower and low not in cand_lower:
            cand_lower.add(low)
            candidate_queue.append(ch)

    if len(channels) < MAX_CHANNELS:
        for curated_url in (
            GH + "itsyebekhe/PSG/main/README.md",
            GH + "shupolol/Free-configs/main/scripts/channels",
        ):
            txt = fetch_url_text(curated_url, timeout=8)
            if txt:
                for ch in extract_curated_list_channels(txt):
                    queue_candidate(ch)

    evicted = set()
    if channels:
        slot = int(time.time() // 1800)
        start = (slot * TG_BATCH_SIZE) % len(channels)
        batch = (channels[start:] + channels[:start])[:TG_BATCH_SIZE]

        def fetch_tg(ch):
            time.sleep(0.25)
            return ch, fetch_url_text(TG + ch, timeout=8)

        with ThreadPoolExecutor(max_workers=4) as pool:
            for ch, html in pool.map(fetch_tg, batch):
                if not html:
                    continue
                is_valid_html = "tgme_page" in html or "<html" in html.lower()
                is_channel = "tgme_channel_info" in html
                found_keys = [
                    k.replace("&amp;", "&").strip()
                    for k in re.findall(r'vless://[^\s"<>\']+', html)
                ]
                if is_valid_html and (not is_channel or len(found_keys) == 0):
                    evicted.add(ch.lower())
                    continue
                keys.update(found_keys)
                for c in extract_tme_links(html):
                    queue_candidate(c)

    if evicted:
        channels = [c for c in channels if c.lower() not in evicted]
        known_lower = {c.lower() for c in channels}

    if len(channels) < MAX_CHANNELS and candidate_queue:
        to_check = candidate_queue[:MAX_CANDIDATES_CHECK]
        with ThreadPoolExecutor(max_workers=4) as pool:
            for ch, verified_keys in zip(to_check, pool.map(verify_channel_is_vpn, to_check)):
                if verified_keys and ch.lower() not in known_lower and len(channels) < MAX_CHANNELS:
                    known_lower.add(ch.lower())
                    channels.append(ch)
                    keys.update(verified_keys)

    with open(CHANNELS_FILE, "w", encoding="utf-8") as f:
        f.write(CHANNELS_HEADER + "\n")
        if channels:
            f.write("\n".join(channels[:MAX_CHANNELS]) + "\n")

    return keys


def parse_vless_params(key):
    base, *_ = key.split("#", 1)
    match = re.match(r'^vless://([^@]+)@(\[[^\]]+\]|[^:/?#]+):(\d+)\??(.*)$', base, re.IGNORECASE)
    if not match:
        return None
    uuid, host, port_str, query = match.groups()
    uuid = uuid.strip()
    if len(uuid) < 32:
        return None
    params = dict(urllib.parse.parse_qsl(query, keep_blank_values=True))
    return {"uuid": uuid, "host": host.strip("[]").lower(), "port": int(port_str), "params": params}


def is_valid_sni(sni):
    sni = sni.strip().lower()
    if "." not in sni or len(sni) < 4 or re.match(r'^\d+\.\d+\.\d+\.\d+$', sni):
        return False
    return not (sni.endswith(BAD_SNI_TLDS) or "fuck" in sni)


def is_good_reality(key):
    key_lower = key.lower()
    if "allowinsecure=1" in key_lower or "allowinsecure=true" in key_lower:
        return False
    if any(bad in key_lower for bad in BAD_KEYWORDS):
        return False

    parsed = parse_vless_params(key)
    if not parsed:
        return False
    p = {k.lower(): v for k, v in parsed["params"].items()}
    if p.get("security", "").lower() != "reality":
        return False

    pbk = p.get("pbk", "").strip()
    sid = p.get("sid", "").strip()
    sni = p.get("sni", "").strip()
    if len(pbk) < 40 or not is_valid_sni(sni):
        return False
    if sid and (len(sid) > 16 or not re.fullmatch(r'[0-9a-fA-F]+', sid)):
        return False
    return True


def check_tls_handshake(key):
    parsed = parse_vless_params(key)
    if not parsed:
        return None
    host, port, p = parsed["host"], parsed["port"], {k.lower(): v for k, v in parsed["params"].items()}
    sni = p.get("sni") or host
    try:
        start = time.time()
        with socket.create_connection((host, port), timeout=1.5) as raw_sock:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            with ctx.wrap_socket(raw_sock, server_hostname=sni):
                ping = int((time.time() - start) * 1000)
                if ping > 1200:
                    return None
                return {"key": key, "parsed": parsed, "host": host, "port": port, "ping": ping}
    except Exception:
        return None


def resolve_countries(hosts):
    geo_map = {}
    unique_hosts = list(set(hosts))
    url = "".join(["http://", "ip-api.", "com/batch?fields=query,countryCode"])
    for i in range(0, len(unique_hosts), 100):
        batch = unique_hosts[i:i + 100]
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(batch).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                for item in json.loads(resp.read().decode("utf-8")):
                    if "query" in item and "countryCode" in item:
                        geo_map[item["query"]] = item["countryCode"]
        except Exception:
            pass
    return geo_map


def build_xray_config(parsed, local_port):
    p = {k.lower(): v for k, v in parsed["params"].items()}
    net = (p.get("type") or "tcp").lower()
    if net == "raw":
        net = "tcp"
    elif net == "splithttp":
        net = "xhttp"

    user = {"id": parsed["uuid"], "encryption": p.get("encryption") or "none"}
    flow = p.get("flow", "").strip()
    if flow and net == "tcp":
        user["flow"] = flow

    stream = {
        "network": net,
        "security": "reality",
        "realitySettings": {
            "serverName": p.get("sni", ""),
            "fingerprint": p.get("fp") or "chrome",
            "publicKey": p.get("pbk", ""),
            "shortId": p.get("sid", ""),
            "spiderX": p.get("spx", ""),
        },
    }
    if net == "grpc":
        stream["grpcSettings"] = {"serviceName": p.get("servicename", "")}
    elif net == "ws":
        ws_headers = {"Host": p.get("host", "")} if p.get("host") else {}
        stream["wsSettings"] = {"path": p.get("path", "/"), "headers": ws_headers}
    elif net == "xhttp":
        stream["xhttpSettings"] = {"path": p.get("path", "/"), "host": p.get("host", "")}
    elif net == "httpupgrade":
        stream["httpupgradeSettings"] = {"path": p.get("path", "/"), "host": p.get("host", "")}
    elif net == "tcp" and p.get("headertype", "").lower() == "http":
        stream["tcpSettings"] = {"header": {"type": "http"}}

    return {
        "log": {"loglevel": "none"},
        "inbounds": [{"listen": "127.0.0.1", "port": local_port, "protocol": "http", "settings": {}}],
        "outbounds": [{
            "protocol": "vless",
            "settings": {"vnext": [{"address": parsed["host"], "port": parsed["port"], "users": [user]}]},
            "streamSettings": stream,
        }],
    }


def verify_with_xray(xray_bin, item, port):
    cfg_path = None
    proc = None
    try:
        cfg = build_xray_config(item["parsed"], port)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
            json.dump(cfg, tf)
            cfg_path = tf.name

        proc = subprocess.Popen(
            [xray_bin, "run", "-c", cfg_path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        ready = False
        for _ in range(25):
            if proc.poll() is not None:
                return None
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.15):
                    ready = True
                    break
            except Exception:
                time.sleep(0.06)
        if not ready:
            return None

        proxy_url = f"http://127.0.0.1:{port}"
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({"http": proxy_url, "https": proxy_url})
        )
        test_url = "".join(["https://", "www.gstatic.com", "/generate_204"])
        req = urllib.request.Request(test_url, headers={"User-Agent": "Mozilla/5.0"})
        start = time.time()
        with opener.open(req, timeout=3.0) as resp:
            if resp.status in (200, 204):
                real_ms = int((time.time() - start) * 1000)
                if real_ms > MAX_PING_MS:
                    return None
                return {**item, "ping": real_ms}
    except Exception:
        return None
    finally:
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(timeout=1.5)
            except Exception:
                proc.kill()
        if cfg_path and os.path.exists(cfg_path):
            try:
                os.remove(cfg_path)
            except Exception:
                pass
    return None


def main():
    all_keys = fetch_all_sources()
    candidates, seen = [], set()
    for k in all_keys:
        if not is_good_reality(k):
            continue
        parsed = parse_vless_params(k)
        ep = f"{parsed['host']}:{parsed['port']}"
        if ep not in seen:
            seen.add(ep)
            candidates.append(k)

    tls_ok = []
    with ThreadPoolExecutor(max_workers=100) as pool:
        for res in pool.map(check_tls_handshake, candidates[:3000]):
            if res:
                tls_ok.append(res)

    geo_map = resolve_countries([w["host"] for w in tls_ok])
    geo_filtered = []
    for w in tls_ok:
        cc = geo_map.get(w["host"], "")
        if cc in BAD_COUNTRIES:
            continue
        w["cc"] = cc
        w["prio"] = PRIORITY_COUNTRIES.get(cc, 20)
        geo_filtered.append(w)

    geo_filtered.sort(key=lambda x: (x["prio"], x["ping"]))

    xray_bin = shutil.which("xray")
    verified = []
    if xray_bin and geo_filtered:
        top_batch = geo_filtered[:450]
        with ThreadPoolExecutor(max_workers=25) as pool:
            futures = [
                pool.submit(verify_with_xray, xray_bin, item, 21000 + idx)
                for idx, item in enumerate(top_batch)
            ]
            for fut in futures:
                res = fut.result()
                if res:
                    verified.append(res)
    else:
        verified = [w for w in geo_filtered if w["ping"] <= MAX_PING_MS]

    verified.sort(key=lambda x: (x["prio"], x["ping"]))
    pool_keys = []
    for w in verified[:250]:
        cc = w.get("cc", "")
        flag = COUNTRY_FLAGS.get(cc, f"🌐 {cc}" if cc else "🌐 EU/US")
        base_key, *_ = w["key"].split("#", 1)
        new_name = urllib.parse.quote(f"{flag} [REALITY] • {w['ping']}ms")
        pool_keys.append(f"{base_key}#{new_name}")

    if pool_keys:
        with open(POOL_FILE, "w", encoding="utf-8") as f:
            f.write(base64.b64encode("\n".join(pool_keys).encode("utf-8")).decode("utf-8"))
        with open(SUB_FILE, "w", encoding="utf-8") as f:
            f.write(base64.b64encode("\n".join(pool_keys[:70]).encode("utf-8")).decode("utf-8"))


if __name__ == "__main__":
    main()
