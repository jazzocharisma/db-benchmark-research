const fs   = require("fs");
const path = require("path");

// Baca laporan yang sudah ada, tambahkan section baru
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, HeadingLevel, BorderStyle, WidthType,
  ShadingType, VerticalAlign, LevelFormat
} = require("docx");

// ── Load CSV ──────────────────────────────────────────────────
function loadCSV(filepath) {
  const lines  = fs.readFileSync(filepath, "utf8").trim().split("\n");
  const header = lines[0].split(",");
  return lines.slice(1).map(line => {
    const vals = line.split(",");
    const obj  = {};
    header.forEach((h, i) => { obj[h.trim()] = vals[i] ? vals[i].trim() : ""; });
    return obj;
  });
}

const BASE    = path.join(process.env.HOME, "db-benchmark");
const DATACSV = path.join(BASE, "analysis", "data", "results_raw.csv");
const OUTFILE = path.join(BASE, "analysis", "Perbandingan_REF1_REF2.docx");
const rows    = loadCSV(DATACSV);

function getVal(db, wl, vol, thread, col) {
  const row = rows.find(r =>
    r.database === db && r.workload === wl &&
    r.volume === vol && parseInt(r.threads) === thread
  );
  if (!row) return null;
  const v = parseFloat(row[col]);
  return isNaN(v) ? null : v;
}

function fmt0(v) {
  if (v === null) return "-";
  return Math.round(v).toLocaleString("id-ID");
}
function fmt1(v) {
  if (v === null) return "-";
  return v.toLocaleString("id-ID", {minimumFractionDigits:1, maximumFractionDigits:1});
}

// ── Style helpers ─────────────────────────────────────────────
const B  = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
const BS = { top: B, bottom: B, left: B, right: B };

function txt(text, opts = {}) {
  return new TextRun({ text: String(text), font: "Times New Roman", size: 24, ...opts });
}
function para(text, opts = {}) {
  return new Paragraph({
    children: [txt(text)],
    spacing: { after: 200 },
    ...opts
  });
}
function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    children: [new TextRun({ text, font: "Times New Roman", size: 26, bold: true, color: "000000" })],
    spacing: { before: 300, after: 160 },
  });
}
function h3(text) {
  return new Paragraph({
    children: [new TextRun({ text, font: "Times New Roman", size: 24, bold: true })],
    spacing: { before: 200, after: 120 },
  });
}
function caption(text) {
  return new Paragraph({
    children: [txt(text, { italics: true, size: 22 })],
    alignment: AlignmentType.CENTER,
    spacing: { before: 80, after: 240 },
  });
}
function hCell(text, w) {
  return new TableCell({
    borders: BS, width: { size: w, type: WidthType.DXA },
    shading: { fill: "D9D9D9", type: ShadingType.CLEAR },
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    verticalAlign: VerticalAlign.CENTER,
    children: [new Paragraph({
      alignment: AlignmentType.CENTER,
      children: [txt(text, { bold: true, size: 20 })],
    })],
  });
}
function dCell(text, w, align = AlignmentType.CENTER) {
  return new TableCell({
    borders: BS, width: { size: w, type: WidthType.DXA },
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    children: [new Paragraph({
      alignment: align,
      children: [txt(String(text), { size: 20 })],
    })],
  });
}

// ════════════════════════════════════════════════════════════
// TABEL PERBANDINGAN REF-1
// ════════════════════════════════════════════════════════════

// Tabel A: Throughput MySQL vs MongoDB — Workload A
function tabelRef1_WLA() {
  const c = [800,1200,1440,1440,1440,1440,1680,680];
  const threadList = [4, 8, 16];
  const volList    = [["low","100K"],["high","1M"]];

  const tableRows = [
    new TableRow({ children: [
      hCell("Vol",c[0]), hCell("Thread",c[1]),
      hCell("MySQL\n(ops/s)",c[2]), hCell("MongoDB\n(ops/s)",c[3]),
      hCell("Selisih\n(ops/s)",c[4]), hCell("Rasio",c[5]),
      hCell("Unggul",c[6]), hCell("REF-1",c[7])
    ]}),
  ];

  volList.forEach(([vol, volLabel]) => {
    threadList.forEach((t, ti) => {
      const my = getVal("mysql",   "workload_a", vol, t, "throughput_ops");
      const mo = getVal("mongodb", "workload_a", vol, t, "throughput_ops");
      const sel = (my&&mo) ? Math.abs(Math.round(my-mo)).toLocaleString("id-ID") : "-";
      const rat = (my&&mo) ? (Math.max(my,mo)/Math.min(my,mo)).toFixed(2)+"x" : "-";
      const unggul = my > mo ? "MySQL" : "MongoDB";
      const ref1   = "MongoDB";
      const konsisten = unggul === ref1 ? "✅" : "❌";
      tableRows.push(new TableRow({ children: [
        ti===0 ? dCell(volLabel,c[0]) : dCell("",c[0]),
        dCell(t+"T", c[1]),
        dCell(fmt0(my), c[2]),
        dCell(fmt0(mo), c[3]),
        dCell(sel, c[4]),
        dCell(rat, c[5]),
        dCell(unggul, c[6]),
        dCell(konsisten, c[7]),
      ]}));
    });
  });

  return new Table({ width:{size:9360,type:WidthType.DXA}, columnWidths:c, rows:tableRows });
}

// Tabel B: Throughput MySQL vs MongoDB — Workload C
function tabelRef1_WLC() {
  const c = [800,1200,1440,1440,1440,1440,1680,680];
  const threadList = [4, 8];
  const volList    = [["low","100K"],["high","1M"]];

  const tableRows = [
    new TableRow({ children: [
      hCell("Vol",c[0]), hCell("Thread",c[1]),
      hCell("MySQL\n(ops/s)",c[2]), hCell("MongoDB\n(ops/s)",c[3]),
      hCell("Selisih\n(ops/s)",c[4]), hCell("Rasio",c[5]),
      hCell("Unggul",c[6]), hCell("REF-1",c[7])
    ]}),
  ];

  volList.forEach(([vol, volLabel]) => {
    threadList.forEach((t, ti) => {
      const my = getVal("mysql",   "workload_c", vol, t, "throughput_ops");
      const mo = getVal("mongodb", "workload_c", vol, t, "throughput_ops");
      const sel = (my&&mo) ? Math.abs(Math.round(my-mo)).toLocaleString("id-ID") : "-";
      const rat = (my&&mo) ? (Math.max(my,mo)/Math.min(my,mo)).toFixed(2)+"x" : "-";
      const unggul = my > mo ? "MySQL" : "MongoDB";
      tableRows.push(new TableRow({ children: [
        ti===0 ? dCell(volLabel,c[0]) : dCell("",c[0]),
        dCell(t+"T", c[1]),
        dCell(fmt0(my), c[2]),
        dCell(fmt0(mo), c[3]),
        dCell(sel, c[4]),
        dCell(rat, c[5]),
        dCell(unggul, c[6]),
        dCell(unggul==="MongoDB"?"✅":"❌", c[7]),
      ]}));
    });
  });

  return new Table({ width:{size:9360,type:WidthType.DXA}, columnWidths:c, rows:tableRows });
}

// Tabel C: Throughput MySQL vs MongoDB — Workload F
function tabelRef1_WLF() {
  const c = [800,1200,1440,1440,1440,1440,1680,680];
  const threadList = [4, 8];
  const volList    = [["low","100K"],["high","1M"]];

  const tableRows = [
    new TableRow({ children: [
      hCell("Vol",c[0]), hCell("Thread",c[1]),
      hCell("MySQL\n(ops/s)",c[2]), hCell("MongoDB\n(ops/s)",c[3]),
      hCell("Selisih\n(ops/s)",c[4]), hCell("Rasio",c[5]),
      hCell("Unggul",c[6]), hCell("REF-1",c[7])
    ]}),
  ];

  volList.forEach(([vol, volLabel]) => {
    threadList.forEach((t, ti) => {
      const my = getVal("mysql",   "workload_f", vol, t, "throughput_ops");
      const mo = getVal("mongodb", "workload_f", vol, t, "throughput_ops");
      const sel = (my&&mo) ? Math.abs(Math.round(my-mo)).toLocaleString("id-ID") : "-";
      const rat = (my&&mo) ? (Math.max(my,mo)/Math.min(my,mo)).toFixed(2)+"x" : "-";
      const unggul = my > mo ? "MySQL" : "MongoDB";
      tableRows.push(new TableRow({ children: [
        ti===0 ? dCell(volLabel,c[0]) : dCell("",c[0]),
        dCell(t+"T", c[1]),
        dCell(fmt0(my), c[2]),
        dCell(fmt0(mo), c[3]),
        dCell(sel, c[4]),
        dCell(rat, c[5]),
        dCell(unggul, c[6]),
        dCell(unggul==="MongoDB"?"✅":"❌", c[7]),
      ]}));
    });
  });

  return new Table({ width:{size:9360,type:WidthType.DXA}, columnWidths:c, rows:tableRows });
}

// Tabel D: Latency READ — perbandingan REF-1 vs penelitian ini
function tabelRef1_Latency() {
  const c = [800,1200,1560,1560,1560,1560,1120];
  // REF-1 melaporkan avg latency READ workload C single thread (µs)
  // Dari Figure 29 paper REF-1: MySQL ~238µs, MongoDB ~258µs (12500 ops)
  // MySQL ~210µs, MongoDB ~197µs (50000 ops)
  // MySQL ~252µs, MongoDB ~181µs (100000 ops)
  const ref1Data = [
    ["12.500", "238", "258"],
    ["50.000", "210", "197"],
    ["100.000","252", "181"],
  ];

  const myLowT1  = getVal("mysql",   "workload_c","low",1,"read_avg_latency_us");
  const moLowT1  = getVal("mongodb", "workload_c","low",1,"read_avg_latency_us");
  const myHighT1 = getVal("mysql",   "workload_c","high",1,"read_avg_latency_us");
  const moHighT1 = getVal("mongodb", "workload_c","high",1,"read_avg_latency_us");

  return new Table({
    width:{size:9360,type:WidthType.DXA}, columnWidths:c,
    rows:[
      new TableRow({ children:[
        hCell("Sumber",c[0]), hCell("Ops Count",c[1]),
        hCell("MySQL Avg\nRead (µs)",c[2]), hCell("MongoDB Avg\nRead (µs)",c[3]),
        hCell("Lebih Rendah",c[4]), hCell("Selisih (µs)",c[5]),
        hCell("Ket.",c[6])
      ]}),
      // REF-1 data
      ...ref1Data.map(([ops, my, mo], i) => new TableRow({ children:[
        i===0?dCell("REF-1",c[0]):dCell("",c[0]),
        dCell(ops, c[1]),
        dCell(my,  c[2]),
        dCell(mo,  c[3]),
        dCell(parseInt(my)<parseInt(mo)?"MySQL":"MongoDB", c[4]),
        dCell(Math.abs(parseInt(my)-parseInt(mo))+"", c[5]),
        dCell("1 Thread", c[6]),
      ]})),
      // Penelitian ini
      new TableRow({ children:[
        dCell("Ini",c[0]),
        dCell("100K (Low)",c[1]),
        dCell(fmt1(myLowT1),c[2]),
        dCell(fmt1(moLowT1),c[3]),
        dCell(myLowT1<moLowT1?"MySQL":"MongoDB",c[4]),
        dCell(myLowT1&&moLowT1?Math.abs(Math.round(myLowT1-moLowT1))+"":"-",c[5]),
        dCell("1 Thread",c[6]),
      ]}),
      new TableRow({ children:[
        dCell("Ini",c[0]),
        dCell("1M (High)",c[1]),
        dCell(fmt1(myHighT1),c[2]),
        dCell(fmt1(moHighT1),c[3]),
        dCell(myHighT1<moHighT1?"MySQL":"MongoDB",c[4]),
        dCell(myHighT1&&moHighT1?Math.abs(Math.round(myHighT1-moHighT1))+"":"-",c[5]),
        dCell("1 Thread",c[6]),
      ]}),
    ],
  });
}

// Tabel E: Perbandingan spesifikasi lingkungan REF-1 vs penelitian ini
function tabelSpekPerbandingan() {
  const c = [2800,3280,3280];
  const data = [
    ["Versi MySQL",        "5.7.31",                "8.0"],
    ["Versi MongoDB",      "4.4.0",                 "7.0"],
    ["Platform",           "AWS EC2 t2.large",      "Docker (WSL2)"],
    ["RAM",                "8 GB (tidak dibatasi)",  "3 GB per container"],
    ["CPU",                "2 core, 1 CPU",          "2 CPU per container"],
    ["InnoDB Buffer Pool", "Default (128 MB)",       "2 GB (dikonfigurasi)"],
    ["Thread yang diuji",  "4, 8, 16, 32",           "1, 4, 8, 16"],
    ["Workload",           "A, C, F",                "A, B, C, D, E, F"],
    ["Ops Count",          "12.500–200.000",         "100.000 & 1.000.000"],
    ["Distribusi akses",   "Zipfian",                "Zipfian"],
    ["YCSB Versi",         "0.17.0",                 "0.17.0"],
  ];

  return new Table({
    width:{size:9360,type:WidthType.DXA}, columnWidths:c,
    rows:[
      new TableRow({ children:[
        hCell("Parameter",c[0]),
        hCell("REF-1 (Pandey, 2020)",c[1]),
        hCell("Penelitian Ini",c[2]),
      ]}),
      ...data.map(([param,ref1,ini]) => new TableRow({ children:[
        dCell(param,c[0],AlignmentType.LEFT),
        dCell(ref1, c[1],AlignmentType.LEFT),
        dCell(ini,  c[2],AlignmentType.LEFT),
      ]})),
    ],
  });
}

// Tabel F: Perbandingan spesifikasi REF-2 vs penelitian ini
function tabelSpekRef2() {
  const c = [2800,3280,3280];
  const data = [
    ["Versi CockroachDB",  "20.x (tidak disebutkan)","23.2"],
    ["Platform",           "AWS EC2 i3.4xlarge",     "Docker (WSL2)"],
    ["Jumlah Node",        "3 node",                  "1 node (single)"],
    ["RAM per Node",       "122 GB",                  "3 GB"],
    ["Total RAM",          "366 GB",                  "3 GB"],
    ["Dataset",            "100 juta key",            "1 juta record"],
    ["YCSB Versi",         "0.17.0",                  "0.17.0"],
    ["Binding",            "PostgreSQL/JDBC",          "PostgreSQL/JDBC"],
    ["Workload",           "A, B, C, D, E, F",        "A, B, C, D, E, F"],
    ["Metrik",             "Throughput, P95, P99",    "Throughput, Avg, P95, P99"],
    ["Rasio Resource",     "40x lebih besar",         "Baseline penelitian ini"],
  ];

  return new Table({
    width:{size:9360,type:WidthType.DXA}, columnWidths:c,
    rows:[
      new TableRow({ children:[
        hCell("Parameter",c[0]),
        hCell("REF-2 (ScyllaDB, 2024)",c[1]),
        hCell("Penelitian Ini",c[2]),
      ]}),
      ...data.map(([param,ref2,ini]) => new TableRow({ children:[
        dCell(param,c[0],AlignmentType.LEFT),
        dCell(ref2, c[1],AlignmentType.LEFT),
        dCell(ini,  c[2],AlignmentType.LEFT),
      ]})),
    ],
  });
}

// Tabel G: Perbandingan throughput CockroachDB per workload vs REF-2
function tabelRef2_Detail() {
  const c = [800,1920,1920,1440,1440,1840];
  const ref2 = {
    workload_a: 12000, workload_b: 18000, workload_c: 20000,
    workload_d: 15000, workload_e: 8000,  workload_f: 10000
  };
  // Catatan: REF-2 hanya melaporkan A, B, C secara eksplisit
  // D, E, F adalah estimasi dari grafik REF-2
  const ref2Notes = {
    workload_a:"Eksplisit", workload_b:"Eksplisit", workload_c:"Eksplisit",
    workload_d:"Estimasi", workload_e:"Estimasi", workload_f:"Estimasi"
  };
  const wls = ["workload_a","workload_b","workload_c","workload_d","workload_e","workload_f"];
  const wlLabel = {
    workload_a:"A",workload_b:"B",workload_c:"C",
    workload_d:"D",workload_e:"E",workload_f:"F"
  };

  return new Table({
    width:{size:9360,type:WidthType.DXA}, columnWidths:c,
    rows:[
      new TableRow({ children:[
        hCell("WL",c[0]),
        hCell("Penelitian Ini\n(ops/s)",c[1]),
        hCell("REF-2 AWS EC2\n(ops/s)",c[2]),
        hCell("Rasio\n(%)",c[3]),
        hCell("Perbedaan\nResource",c[4]),
        hCell("Keterangan\nREF-2",c[5]),
      ]}),
      ...wls.map(wl => {
        const v   = getVal("cockroachdb", wl, "high", 4, "throughput_ops");
        const ref = ref2[wl];
        const pct = v ? (v/ref*100).toFixed(1)+"%" : "-";
        return new TableRow({ children:[
          dCell(wlLabel[wl], c[0]),
          dCell(fmt0(v),     c[1]),
          dCell(ref.toLocaleString("id-ID"), c[2]),
          dCell(pct,         c[3]),
          dCell("40x RAM",   c[4]),
          dCell(ref2Notes[wl], c[5]),
        ]});
      }),
    ],
  });
}

// ════════════════════════════════════════════════════════════
// ISI DOKUMEN TAMBAHAN
// ════════════════════════════════════════════════════════════
const children = [];

children.push(
  new Paragraph({
    heading: HeadingLevel.HEADING_1,
    children: [new TextRun({
      text: "LAMPIRAN — ANALISIS PERBANDINGAN DETAIL DENGAN PENELITIAN TERDAHULU",
      font: "Times New Roman", size: 28, bold: true, color: "000000"
    })],
    spacing: { before: 400, after: 200 },
  }),

  para("Bagian ini menyajikan analisis perbandingan yang lebih mendalam antara hasil penelitian ini dengan dua paper acuan utama: Pandey (2020) sebagai REF-1 dan ScyllaDB Benchmark (2024) sebagai REF-2."),

  // ── BAGIAN 1: PERBANDINGAN DENGAN REF-1 ─────────────────
  h2("1. Perbandingan Mendalam dengan REF-1 (Pandey, 2020)"),

  h3("1.1 Perbedaan Spesifikasi Lingkungan"),
  para("Sebelum membandingkan angka, penting untuk memahami perbedaan spesifikasi antara REF-1 dan penelitian ini karena perbedaan ini menjelaskan mengapa hasil bisa berbeda secara signifikan:"),
  tabelSpekPerbandingan(),
  caption("Tabel A. Perbandingan Spesifikasi Lingkungan: REF-1 vs Penelitian Ini"),

  para("Perbedaan paling kritis adalah konfigurasi InnoDB Buffer Pool. REF-1 kemungkinan menggunakan nilai default MySQL yaitu 128 MB, sementara penelitian ini mengkonfigurasi buffer pool sebesar 2 GB (setara 67% dari total RAM yang dialokasikan untuk MySQL). Ini adalah faktor utama yang menjelaskan perbedaan hasil antara kedua penelitian."),

  h3("1.2 Perbandingan Throughput — Workload A (50% Read / 50% Update)"),
  para("REF-1 melaporkan MongoDB secara konsisten unggul atas MySQL pada workload A untuk semua konfigurasi thread dan ops count. Kolom REF-1 menunjukkan apakah hasil penelitian ini konsisten (✅) atau berbeda (❌) dengan temuan REF-1:"),
  tabelRef1_WLA(),
  caption("Tabel B. Perbandingan Throughput Workload A: MySQL vs MongoDB"),

  para("Hasil penelitian ini menunjukkan pola yang menarik: pada low volume (100K record), MongoDB masih unggul atas MySQL — konsisten dengan REF-1. Namun pada high volume (1M record), MySQL berbalik unggul. Ini berbeda dengan kesimpulan REF-1 yang menyatakan MongoDB selalu lebih baik. Penjelasan ilmiahnya: pada dataset 1M record dengan InnoDB buffer pool 2 GB, hampir seluruh dataset masuk ke memori MySQL sehingga operasi baca-tulis menjadi sangat cepat. REF-1 dengan buffer pool default 128 MB tidak mendapatkan keuntungan ini, sehingga MySQL sering melakukan disk I/O yang lambat."),

  h3("1.3 Perbandingan Throughput — Workload C (100% Read)"),
  para("REF-1 melaporkan MongoDB unggul sekitar 25% atas MySQL pada workload C untuk dataset besar (di atas 100.000 ops). Penelitian ini menunjukkan hasil yang berlawanan:"),
  tabelRef1_WLC(),
  caption("Tabel C. Perbandingan Throughput Workload C: MySQL vs MongoDB"),

  para("MySQL dalam penelitian ini unggul 31–92% atas MongoDB pada workload C — berlawanan dengan REF-1 yang melaporkan MongoDB unggul 25%. Perbedaan ini sangat signifikan dan dapat dijelaskan oleh tiga faktor: pertama, MySQL 8.0 memiliki query optimizer yang jauh lebih baik dari MySQL 5.7 yang digunakan REF-1; kedua, konfigurasi InnoDB buffer pool 2 GB memungkinkan seluruh dataset (100K–1M record) tersimpan di RAM; ketiga, MongoDB 7.0 menggunakan WiredTiger dengan cache 2 GB tetapi cache ini harus dibagi antara data dan index, sehingga pada dataset besar efisiensinya berkurang."),

  h3("1.4 Perbandingan Throughput — Workload F (50% Read / 50% RMW)"),
  para("REF-1 melaporkan MongoDB unggul sekitar 2x atas MySQL pada workload F dengan 4 thread, dan 1,5x dengan 8 thread:"),
  tabelRef1_WLF(),
  caption("Tabel D. Perbandingan Throughput Workload F: MySQL vs MongoDB"),

  para("Pada low volume, MongoDB masih unggul di 4 thread (konsisten dengan REF-1), namun MySQL berbalik unggul di 8 thread dan pada high volume. Workload F yang melibatkan read-modify-write (RMW) sangat sensitif terhadap konfigurasi memori — MySQL dengan buffer pool besar dapat menyelesaikan siklus baca-modifikasi-tulis hampir seluruhnya di RAM, sementara MongoDB harus mengelola journaling WiredTiger yang menambah overhead."),

  h3("1.5 Perbandingan Latency READ — Workload C"),
  para("REF-1 melaporkan latency READ menggunakan Workload C dengan single thread. Dari Figure 29 paper REF-1, angka yang dilaporkan adalah sebagai berikut:"),
  tabelRef1_Latency(),
  caption("Tabel E. Perbandingan Latency READ Workload C: REF-1 vs Penelitian Ini"),

  para("Terdapat perbedaan menarik dalam latency: REF-1 melaporkan pada ops count kecil (12.500) MySQL lebih rendah latency-nya, namun pada ops count besar (100.000+) MongoDB lebih rendah. Penelitian ini menunjukkan MySQL konsisten memiliki latency lebih rendah baik pada low maupun high volume. Ini kembali mengkonfirmasi bahwa konfigurasi InnoDB buffer pool yang optimal adalah faktor penentu utama performa MySQL dalam penelitian ini."),

  h3("1.6 Ringkasan Konsistensi dengan REF-1"),
  new Table({
    width:{size:9360,type:WidthType.DXA},
    columnWidths:[1600,2400,2400,2960],
    rows:[
      new TableRow({ children:[
        hCell("Aspek",1600),
        hCell("Temuan REF-1",2400),
        hCell("Temuan Penelitian Ini",2400),
        hCell("Konsisten?",2960),
      ]}),
      new TableRow({ children:[
        dCell("WL-A Low Vol",1600,AlignmentType.LEFT),
        dCell("MongoDB unggul",2400,AlignmentType.LEFT),
        dCell("MongoDB unggul",2400,AlignmentType.LEFT),
        dCell("✅ Konsisten",2960,AlignmentType.LEFT),
      ]}),
      new TableRow({ children:[
        dCell("WL-A High Vol",1600,AlignmentType.LEFT),
        dCell("MongoDB unggul",2400,AlignmentType.LEFT),
        dCell("MySQL unggul",2400,AlignmentType.LEFT),
        dCell("❌ Berbeda — karena InnoDB buffer pool 2GB",2960,AlignmentType.LEFT),
      ]}),
      new TableRow({ children:[
        dCell("WL-C semua vol",1600,AlignmentType.LEFT),
        dCell("MongoDB ~25% lebih baik",2400,AlignmentType.LEFT),
        dCell("MySQL 31–92% lebih baik",2400,AlignmentType.LEFT),
        dCell("❌ Berbeda — MySQL 8.0 vs 5.7, buffer pool",2960,AlignmentType.LEFT),
      ]}),
      new TableRow({ children:[
        dCell("WL-F Low T=4",1600,AlignmentType.LEFT),
        dCell("MongoDB ~2x lebih baik",2400,AlignmentType.LEFT),
        dCell("MongoDB ~1,1x lebih baik",2400,AlignmentType.LEFT),
        dCell("✅ Sebagian — arah sama, magnitude berbeda",2960,AlignmentType.LEFT),
      ]}),
      new TableRow({ children:[
        dCell("WL-F High Vol",1600,AlignmentType.LEFT),
        dCell("MongoDB unggul",2400,AlignmentType.LEFT),
        dCell("MySQL unggul",2400,AlignmentType.LEFT),
        dCell("❌ Berbeda — buffer pool + MySQL 8.0",2960,AlignmentType.LEFT),
      ]}),
      new TableRow({ children:[
        dCell("Pola Thread",1600,AlignmentType.LEFT),
        dCell("Thread meningkatkan throughput keduanya",2400,AlignmentType.LEFT),
        dCell("Thread meningkatkan throughput keduanya",2400,AlignmentType.LEFT),
        dCell("✅ Konsisten",2960,AlignmentType.LEFT),
      ]}),
    ],
  }),
  caption("Tabel F. Ringkasan Konsistensi Hasil dengan REF-1"),

  para("Dari 6 aspek yang dibandingkan, 2 aspek konsisten penuh, 1 aspek konsisten sebagian, dan 3 aspek berbeda. Perbedaan ini tidak menunjukkan ada yang salah dari kedua penelitian — melainkan mencerminkan pengaruh nyata dari perbedaan konfigurasi: versi database (MySQL 5.7 vs 8.0, MongoDB 4.4 vs 7.0) dan konfigurasi buffer pool yang dioptimalkan dalam penelitian ini."),

  // ── BAGIAN 2: PERBANDINGAN DENGAN REF-2 ─────────────────
  h2("2. Perbandingan Mendalam dengan REF-2 (ScyllaDB, 2024)"),

  h3("2.1 Perbedaan Spesifikasi Lingkungan"),
  para("REF-2 menggunakan infrastruktur enterprise skala besar yang sangat berbeda dari penelitian ini:"),
  tabelSpekRef2(),
  caption("Tabel G. Perbandingan Spesifikasi Lingkungan: REF-2 vs Penelitian Ini"),

  para("Perbedaan resource yang paling mencolok adalah RAM: REF-2 menggunakan 122 GB per node (3 node = 366 GB total) sementara penelitian ini hanya menggunakan 3 GB untuk CockroachDB. Ini adalah perbedaan 40x yang secara langsung mempengaruhi kapasitas CockroachDB dalam mengelola dataset, cache, dan concurrent connections."),

  h3("2.2 Perbandingan Throughput CockroachDB per Workload"),
  para("REF-2 melaporkan throughput CockroachDB secara eksplisit untuk workload A, B, dan C. Untuk workload D, E, dan F, nilai REF-2 merupakan estimasi dari grafik yang dipublikasikan:"),
  tabelRef2_Detail(),
  caption("Tabel H. Perbandingan Throughput CockroachDB: Penelitian Ini vs REF-2"),

  para("Penelitian ini mencapai 15,9–20,6% dari performa REF-2 untuk workload yang dilaporkan secara eksplisit (A, B, C). Jika dipertimbangkan bahwa perbedaan resource adalah 40x (3 GB vs 122 GB), maka secara proporsional CockroachDB dalam penelitian ini mencapai 15,9–20,6% dari performa dengan hanya 2,5% dari resource yang tersedia di REF-2. Ini menunjukkan efisiensi yang relatif baik mengingat keterbatasan resource."),

  h3("2.3 Konsistensi Pola Throughput Antar Workload"),
  para("Temuan terpenting dari perbandingan dengan REF-2 adalah konsistensi pola throughput CockroachDB. Pada REF-2 dengan enterprise hardware, urutan throughput adalah C > B > D > A > F > E. Pada penelitian ini dengan Docker 3 GB, urutannya adalah:"),
  new Table({
    width:{size:9360,type:WidthType.DXA},
    columnWidths:[1200,1680,1680,1680,1680,1440],
    rows:[
      new TableRow({ children:[
        hCell("Ranking",1200),
        hCell("REF-2 (ops/s)",1680),
        hCell("Penelitian Ini\n(ops/s)",1680),
        hCell("WL REF-2",1680),
        hCell("WL Penelitian",1680),
        hCell("Konsisten",1440),
      ]}),
      ...[
        ["1","~20.000","3.182","C","C","✅"],
        ["2","~18.000","3.133","B","D","⚠️"],
        ["3","~15.000","3.030","D","B","⚠️"],
        ["4","~12.000","2.468","A","A","✅"],
        ["5","~10.000","1.726","F","F","✅"],
        ["6","~8.000", "1.714","E","E","✅"],
      ].map(([rank,ref2v,iniv,wlRef2,wlIni,ok]) =>
        new TableRow({ children:[
          dCell(rank,1200), dCell(ref2v,1680), dCell(iniv,1680),
          dCell("WL-"+wlRef2,1680), dCell("WL-"+wlIni,1680), dCell(ok,1440),
        ]})
      ),
    ],
  }),
  caption("Tabel I. Perbandingan Urutan Ranking Throughput CockroachDB: REF-2 vs Penelitian Ini"),

  para("Dari 6 workload, 4 workload (C, A, F, E) memiliki urutan ranking yang identik antara REF-2 dan penelitian ini. Hanya workload B dan D yang bertukar posisi (peringkat 2 dan 3), dan perbedaannya sangat kecil — pada penelitian ini throughput D (3.133) dan B (3.030) hampir sama. Ini mengkonfirmasi bahwa karakteristik performa relatif CockroachDB bersifat deterministik dan konsisten lintas environment yang sangat berbeda."),

  h3("2.4 Analisis Efisiensi Resource"),
  para("Untuk memahami seberapa efisien CockroachDB memanfaatkan resource yang tersedia, berikut analisis rasio throughput per GB RAM:"),
  new Table({
    width:{size:9360,type:WidthType.DXA},
    columnWidths:[2000,2000,2000,1680,1680],
    rows:[
      new TableRow({ children:[
        hCell("Metrik",2000), hCell("REF-2",2000),
        hCell("Penelitian Ini",2000), hCell("Rasio",1680),
        hCell("Interpretasi",1680),
      ]}),
      new TableRow({ children:[
        dCell("RAM CockroachDB",2000,AlignmentType.LEFT),
        dCell("122 GB/node",2000,AlignmentType.LEFT),
        dCell("3 GB",2000,AlignmentType.LEFT),
        dCell("40,7x",1680),
        dCell("Penelitian ini jauh lebih terbatas",1680,AlignmentType.LEFT),
      ]}),
      new TableRow({ children:[
        dCell("Throughput WL-C",2000,AlignmentType.LEFT),
        dCell("~20.000 ops/s",2000,AlignmentType.LEFT),
        dCell("3.182 ops/s",2000,AlignmentType.LEFT),
        dCell("6,3x",1680),
        dCell("REF-2 lebih tinggi",1680,AlignmentType.LEFT),
      ]}),
      new TableRow({ children:[
        dCell("Throughput/GB RAM",2000,AlignmentType.LEFT),
        dCell("163,9 ops/s/GB",2000,AlignmentType.LEFT),
        dCell("1.060,7 ops/s/GB",2000,AlignmentType.LEFT),
        dCell("6,5x",1680),
        dCell("Penelitian ini lebih efisien per GB",1680,AlignmentType.LEFT),
      ]}),
    ],
  }),
  caption("Tabel J. Analisis Efisiensi Resource CockroachDB: REF-2 vs Penelitian Ini"),

  para("Temuan yang sangat menarik: meskipun throughput absolut penelitian ini jauh lebih rendah, efisiensi throughput per GB RAM justru 6,5x lebih tinggi dibanding REF-2. Ini menunjukkan bahwa CockroachDB pada penelitian ini beroperasi lebih efisien dalam memanfaatkan setiap GB RAM yang tersedia — kemungkinan karena pada resource terbatas, CockroachDB meminimalkan overhead yang tidak diperlukan untuk distribusi data."),

  h2("3. Implikasi Temuan Perbandingan"),
  para("Dari perbandingan mendalam dengan REF-1 dan REF-2, terdapat tiga implikasi penting:"),

  new Paragraph({ numbering:{reference:"numbers",level:0}, spacing:{after:160},
    children:[txt("Konfigurasi database lebih berpengaruh dari versi database: Perbedaan hasil terbesar antara penelitian ini dan REF-1 bukan disebabkan oleh perbedaan versi MySQL (5.7 vs 8.0) semata, melainkan terutama oleh konfigurasi InnoDB buffer pool. Ini menjadi pembelajaran penting: dalam membandingkan database, konfigurasi yang digunakan harus dilaporkan secara eksplisit dan lengkap.")] }),

  new Paragraph({ numbering:{reference:"numbers",level:0}, spacing:{after:160},
    children:[txt("Pola perilaku database bersifat deterministik: CockroachDB menunjukkan urutan throughput yang hampir identik antara lingkungan enterprise (REF-2) dan lingkungan containerized terbatas (penelitian ini). Ini menunjukkan bahwa untuk perencanaan kapasitas, hasil benchmark pada skala kecil dapat digunakan untuk memprediksi perilaku relatif pada skala besar.")] }),

  new Paragraph({ numbering:{reference:"numbers",level:0}, spacing:{after:200},
    children:[txt("Lingkungan Docker memberikan hasil yang reproducible: Penggunaan Docker dengan konfigurasi resource yang eksplisit menghasilkan kondisi pengujian yang lebih terkontrol dan dapat direproduksi dibandingkan VM cloud tanpa batasan resource. Ini mendukung Docker sebagai platform yang valid untuk penelitian benchmarking akademis.")] }),
);

// BUILD
const doc = new Document({
  numbering: { config: [
    { reference:"numbers", levels:[{ level:0, format:LevelFormat.DECIMAL, text:"%1.",
        alignment:AlignmentType.LEFT, style:{paragraph:{indent:{left:720,hanging:360}}} }] },
  ]},
  styles: {
    default: { document: { run: { font:"Times New Roman", size:24, color:"000000" } } },
    paragraphStyles: [
      { id:"Heading1", name:"Heading 1", basedOn:"Normal", next:"Normal", quickFormat:true,
        run:{ size:28, bold:true, font:"Times New Roman", color:"000000" },
        paragraph:{ spacing:{before:400,after:200}, outlineLevel:0 } },
      { id:"Heading2", name:"Heading 2", basedOn:"Normal", next:"Normal", quickFormat:true,
        run:{ size:26, bold:true, font:"Times New Roman", color:"000000" },
        paragraph:{ spacing:{before:300,after:160}, outlineLevel:1 } },
    ]
  },
  sections: [{
    properties: { page: {
      size: { width:11906, height:16838 },
      margin: { top:1440, right:1440, bottom:1440, left:1800 }
    }},
    children,
  }]
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(OUTFILE, buf);
  console.log("✅ Dokumen perbandingan berhasil dibuat!");
  console.log("📄 Lokasi: " + OUTFILE);
  console.log("📦 Ukuran: " + (buf.length/1024/1024).toFixed(2) + " MB");
});
