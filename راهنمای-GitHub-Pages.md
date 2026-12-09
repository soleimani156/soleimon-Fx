# دادهٔ زنده با GitHub Pages — بدون Cloudflare، بدون پروکسی

## چرا این راه؟

همهٔ پروکسی‌های عمومی مرده‌اند. این راه **اصلاً پروکسی لازم ندارد** — داده به‌صورت
فایل ثابت روی GitHub Pages سرو می‌شود. همان چیزی که مرورگر بدون هیچ محدودیتی می‌خواند.

```
GitHub Actions (هر ۱۵ دقیقه)
        ↓
   fetch_data.py  ←  Yahoo / Bybit
        ↓
     data.json  (commit)
        ↓
  GitHub Pages (https، رایگان)
        ↓
      اپ شما
```

---

## فایل‌های لازم

| فایل | نقش |
|---|---|
| `index.html` | اپ (نسخهٔ نهایی) |
| `landing.html` | صفحهٔ فروش |
| `manifest.json` + `sw.js` + `icon.png` | PWA |
| `data.json` | دادهٔ فعلی (جایگزین هر ۱۵ دقیقه) |
| `fetch_data.py` | موتور داده |
| `.github/workflows/update-data.yml` | زمان‌بند |

همه در فایل `SoleimonFX-گیت‌هاب.zip` هستند.

---

## مراحل

**۱.** [github.com/new](https://github.com/new) → نام `soleimon-fx` → **Public** → Create

**۲.** **Add file → Upload files** → همهٔ فایل‌ها را آپلود و **Commit** کنید

**۳.** **Add file → Create new file** → نام: `.github/workflows/update-data.yml`
   محتوا را از فایل `update-data.yml` کپی کنید → **Commit**

**۴.** **Settings → Pages** → Source: `Deploy from a branch` → Branch: `main` / `(root)` → **Save**

**۵.** تب **Actions** → **Update market data** → **Run workflow**

**۶.** منتظر بمانید (~۲ دقیقه) → آدرس `https://USERNAME.github.io/soleimon-fx/` باز کنید

---

## نتیجه

| قبل | بعد |
|---|---|
| داده ثابت، تاریخ نصب | داده هر ۱۵ دقیقه تازه |
| فقط آفلاین | آفلاین + آنلاین |
| نیاز به Cloudflare | ❌ |

دکمهٔ **🔄 به‌روزرسانی** پایین اپ، ذخیرهٔ مرورگر را دور می‌زند و نسخهٔ تازه را می‌آورد.

---

## نکات فروش

⚠️ مخزن **Public** → کد برای همه قابل مشاهده.
اگر می‌خواهید مخفی بماند: **GitHub Pro** (۴ دلار/ماه) → مخزن Private + Pages.

**آدرس را برای مشتری بفرستید — نیازی به ارسال فایل نیست.**

---

## عیب‌یابی سریع

| پیام | علت | راه‌حل |
|---|---|---|
| «داده بارگذاری نشد» | Pages فعال نیست یا `data.json` نیست | Settings → Pages + Run workflow |
| «HTTP 404» | آدرس اشتباه | آدرس Pages را دقیق کپی کنید |
| داده قدیمی | cache مرورگر | دکمهٔ 🔄 را بزنید |
| Actions خطا | سهمیهٔ یاهو | ۵ دقیقه صبر، دوباره Run |

---

## تست

باز کن: `https://USERNAME.github.io/soleimon-fx/data.json`

اگر JSON با `"generated"` و `"symbols"` دیدید، همه‌چیز درست است. ✅