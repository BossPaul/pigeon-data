# 血統書表格範本（A4 橫式・五代）

## 用途
固定版型。Paul 給一份血統資料 → 填進 JSON → 產出一頁 A4 橫式血統書 PDF。

## 用法
```bash
cd ~/.openclaw/workspace/血統書表格範本
python3 pedigree_render.py --data data/<檔名>.json --out out/<環號>
```
產出：`out/<環號>/pedigree.pdf`（列印用）、`pedigree.png`（LINE／Discord 預覽）、`pedigree.html`

## 資料格式
- `self`：本鴿。ring / name / sex / color / eye / bloodline / born / breeder / phone
- `ancestors`：30 格，key 是路徑，**F＝公方、M＝母方**，長度＝世代
  - `F`（父）、`M`（母）
  - `FF`／`FM`／`MF`／`MM`（祖父母）
  - 三碼＝曾祖父母、四碼＝高祖父母
  - 每格：ring / name / color / eye / note / mark（mark=true 顯示 ★）
- 空白格填 `{"ring":"","name":""}`，不要留 null

## 版型規格（改動前先看）
- A4 橫式 297×210mm、單頁；頁邊 5mm；表頭 18mm（白底＋金雙框，無鴿舍名、只留電話）
- 欄寬 本鴿46 / G1 56 / G2 54 / G3 52 / G4 52 mm；欄距約 6.75mm
- 卡高 G1 26 / G2 18 / G3 13.6 / G4 9.1 mm
- 公＝藍側條 `#2B5C8A`、母＝紅側條 `#A63A32`
- 字級：環號 7.0pt、名稱 6.5pt、註記 4.9pt；G4 6.8／6.3pt
- **G4 只能兩行（環號＋名稱）**，加第三行一定被裁切
- 世代標籤固定 `top = PAD+HEAD_H+5`，與首張 G4 卡要留 2mm 淨空（否則壓字）
- 連線：`mx` 用欄位邊界算，不可用 `sx+GAPX/2`（本鴿欄會斷線）
- 渲染：Chrome headless；PDF 用 `--print-to-pdf`，PNG 用 `--force-device-scale-factor=4 --window-size=1123,794`

## 檢查清單（每次出圖前）
1. `python3 -c` 讀 PDF 的 MediaBox 確認 297×210、1 頁
2. 用圖檢查：卡片文字有無被裁切、連線是否碰到卡片邊、標籤有無壓到卡片
3. 內容正確性：環號、鴿名逐字核對原始血統書，查不到的欄位寧可空白

## 已完成範例
- `out/BP26-087103/`：BP26-087103（廷峰鴿舍，2026-12-08）
