# PR & Code-Review Triage Agent

Bir GitHub/GitLab reposundaki issue'ları ve PR'ları otomatik olarak analiz eden, kök neden tespiti yapan ve düzeltme önerileri sunan ajan tabanlı bir araç.

---

## Mimari

```
pr-triage-agent/
├── agent/
│   ├── safety_hooks.py     # PreToolUse Bash güvenlik filtresi
│   └── triage_agent.py     # CLI giriş noktası — claude-agent-sdk ile çalışır
├── sandbox_repo/
│   ├── pricing.py          # Örnek e-ticaret modülü (test hedefi)
│   └── test_pricing.py     # pricing.py birim testleri
├── tests/
│   └── test_safety_hooks.py  # safety_hooks birim testleri
├── .github/workflows/
│   └── pr-triage.yml       # GitHub Actions iş akışı
└── pyproject.toml
```

### Veri akışı

```
Kullanıcı / GitHub Actions
        │
        ▼
  triage_agent.py  ──(claude-agent-sdk)──▶  Claude claude-opus-4-6
        │                                         │
        │   allowed_tools: Read, Glob,            │ araç çağrısı
        │   Grep, Edit, Bash                      ▼
        │                               safety_hooks.PreToolUse
        │                                         │
        │                               ┌─────────┴──────────┐
        │                               │ izin ver            │ engelle
        │                               ▼                     ▼
        │                           araç çalışır         hata döner
        ▼
  Kök Neden Raporu  →  stdout / GitHub PR yorumu
```

---

## Güvenlik Kancası Mantığı

`agent/safety_hooks.py`, ajan tarafından çalıştırılmak istenen her Bash komutunu `PreToolUse` aşamasında denetler.

**İzin verilen komutlar:**

| Komut | Örnek |
|-------|-------|
| `pytest` (tüm argümanlarla) | `pytest sandbox_repo -v` |
| `git status` (tüm argümanlarla) | `git status --short` |
| `git diff` (tüm argümanlarla) | `git diff HEAD~1` |

**Engellenen komutlar (örnekler):**

- `rm`, `curl`, `wget`, `pip install`, `git push`, `git commit`
- Zincirleme komutlar: `pytest; rm -rf .`
- Boş komutlar

Engelleme mekanizması: hook `{"decision": "block", "reason": "..."}` döndürdüğünde SDK komutu çalıştırmaz ve nedeni ajana bildirir.

---

## Yerel Kurulum

**Gereksinimler:** Python 3.11+, [uv](https://github.com/astral-sh/uv)

```bash
git clone https://github.com/<kullanici>/pr-triage-agent.git
cd pr-triage-agent

# Sanal ortam oluştur ve bağımlılıkları kur
uv venv
uv pip install -e .

# API anahtarını ayarla
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Ajani çalıştırma

```bash
.venv/bin/python -m agent.triage_agent \
  --repo ./sandbox_repo \
  --issue "pricing modülündeki testler başarısız, indirim hesabı yanlış"
```

Çıktı biçimi:

```
## Kök Neden Analizi
...

## Etkilenen Dosyalar
...

## Önerilen Düzeltmeler
...
```

### Testleri çalıştırma

```bash
# Tüm testler (sandbox_repo + tests/)
.venv/bin/pytest sandbox_repo tests -v

# Yalnızca güvenlik hook testleri
.venv/bin/pytest tests/test_safety_hooks.py -v
```

---

## GitHub Actions Kurulumu

### 1. Secret ekle

Repo → **Settings → Secrets and variables → Actions → New repository secret**

| İsim | Değer |
|------|-------|
| `ANTHROPIC_API_KEY` | `sk-ant-...` |

### 2. İş akışı tetikleyicileri

`.github/workflows/pr-triage.yml` iki olayda tetiklenir:

| Olay | Koşul |
|------|-------|
| `pull_request` (opened / edited) | Her yeni/güncellenen PR |
| `issues` (labeled) | Issue'ya `ai-fix` etiketi eklendiğinde |

### 3. Çalışma adımları

1. Repo checkout
2. Python 3.12 + uv kurulumu
3. `uv pip install -e .`
4. Issue/PR metninden `--issue` argümanı oluşturulur
5. `agent/triage_agent.py` çalıştırılır, çıktı `triage_output.txt`'e kaydedilir
6. Sonuç ilgili PR/Issue'ya otomatik yorum olarak eklenir

### 4. Issue'yu manuel tetikleme

İstediğin bir Issue'yu açıp `ai-fix` etiketi eklemen yeterli — ajan otomatik devreye girer ve analiz sonucunu yorum olarak paylaşır.

---

## Geliştirme Notları

- Ajanın araç kullanımı `allowed_tools` ile kısıtlıdır; `safety_hooks.py` Bash komutlarını ek olarak filtreler.
- `permission_mode="acceptEdits"` yalnızca dosya düzenlemelerine otomatik onay verir; diğer tehlikeli işlemler için onay istenir.
- Model varsayılanı `claude-opus-4-6`; `ClaudeAgentOptions(model=...)` ile değiştirilebilir.
