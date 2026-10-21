const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun,
  WidthType, BorderStyle, ShadingType, ExternalHyperlink,
} = require("docx");

const BLUE = "2F5496";
const DARK = "1F3864";
const BAND = "D9E2F3";
const FONT = "Aptos";
const SZ = 18; // 9 pt, matches template body

// "Label: text" paragraphs. parts = [[bold?, text], ...] or {link}
function para(parts, after = 100) {
  return new Paragraph({
    spacing: { after, line: 264 },
    children: parts.map((p) =>
      p.link
        ? new ExternalHyperlink({ link: p.link, children: [new TextRun({ text: p.link, style: "Hyperlink", font: FONT, size: SZ })] })
        : new TextRun({ text: p[1], bold: p[0], font: FONT, size: SZ })
    ),
  });
}
const B = (t) => [true, t];
const T = (t) => [false, t];
const L = (url) => ({ link: url });

function heading(text) {
  return new Paragraph({
    spacing: { before: 240, after: 100 },
    children: [new TextRun({ text, bold: true, font: FONT, size: 22, color: DARK })],
  });
}

const line = { style: BorderStyle.SINGLE, size: 8, color: BLUE };
const none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };

function cell(text, width, { bold = false, shade = false, header = false, span = 1, children } = {}) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    columnSpan: span,
    shading: shade ? { type: ShadingType.CLEAR, fill: BAND, color: "auto" } : undefined,
    margins: { top: 40, bottom: 40, left: 110, right: 110 },
    borders: { top: none, left: none, right: none, bottom: header ? line : none },
    children: children || [new Paragraph({
      spacing: { line: 252 },
      children: [new TextRun({ text, bold: bold || header, font: FONT, size: SZ, color: BLUE })],
    })],
  });
}

function table(cols, head, rows) {
  const total = cols.reduce((a, b) => a + b, 0);
  return new Table({
    width: { size: total, type: WidthType.DXA },
    columnWidths: cols,
    borders: { top: line, bottom: line, left: none, right: none, insideHorizontal: none, insideVertical: none },
    rows: [
      new TableRow({ tableHeader: true, children: head.map((h, i) => cell(h, cols[i], { header: true })) }),
      ...rows.map((r, idx) => r instanceof TableRow ? r : new TableRow({
        cantSplit: true,
        children: r.map((t, i) => cell(t, cols[i], { bold: i === 0, shade: idx % 2 === 0 })),
      })),
    ],
  });
}

// ---------------------------------------------------------------- Part 3
const part3 = [
  heading("3. Dataset: source, suitability and evidence of access"),
  para([
    B("Dataset name and direct download URL: "),
    T("CDC Diabetes Health Indicators, three class file diabetes_012_health_indicators_BRFSS2015.csv, "),
    L("https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset"),
    T(" (catalogued as UCI #891, "), L("https://archive.ics.uci.edu/dataset/891"), T("). "),
    B("Publisher / provenance: "),
    T("US Centers for Disease Control and Prevention (CDC), 2015 Behavioral Risk Factor Surveillance System (BRFSS), an annual telephone health survey of US adults. Alex Teboul cleaned the original 441,455 responses and 330 variables into this file on Kaggle (2021). "),
    B("Access / license: "),
    T("Free download (free Kaggle account), CC0 Public Domain, so academic use is permitted."),
  ]),
  para([
    B("Approximate size: "), T("253,680 rows × 22 columns; "),
    B("file type: "), T("CSV (about 22 MB); "),
    B("unit of observation: "), T("one row is one adult's survey response. "),
    B("Target field: "), T("Diabetes_012 (0 = no diabetes or diabetes only during pregnancy, 1 = prediabetes, 2 = diabetes). "),
    B("Key predictor fields "), T("(the five selected indicators): Age (13 five year bands, 1 = 18 to 24, 13 = 80 or older); BMI (body mass index, 12 to 98); HighBP (reported high blood pressure, 0/1); HighChol (reported high cholesterol, 0/1); PhysActivity (physical activity outside work in the past 30 days, 0/1). The full model adds the other 16 fields (e.g. GenHlth, DiffWalk, Income)."),
  ]),
  para([
    B("Data quality / limitations (verified on the loaded file): "),
    T("No missing values or out of range codes, but all columns are stored as floats. Classes are imbalanced: 213,703 (84.24%), 4,631 (1.83%), 35,346 (13.93%). 23,899 rows (9.42%) are exact duplicates, nearly all in class 0; identical answers can come from different people, so these will be investigated, not dropped automatically. 1,834 predictor patterns carry more than one label, and 868 rows have BMI ≥ 60. Labels are self reported, so undiagnosed cases sit in class 0, and the data covers one US survey year. UCI lists 35 features with lab results; this file has 21 survey predictors and no lab values."),
  ]),
  para([B("Evidence that data has been loaded (required):")], 60),
  table([2400, 7680], ["Python check", "Actual output"], [
    ["df.shape", "(253680, 22)"],
    new TableRow({ children: [cell("df.head()", 2400, { bold: true }), cell("See below", 7680)] }),
    new TableRow({ children: [cell("", 10080, { span: 2, children: [new Paragraph({ children: [
      new ImageRun({ type: "png", data: fs.readFileSync("/home/claude/cis4020-diabetes-project/outputs/df_head.png"),
        transformation: { width: 650, height: Math.round(650 * 413 / 1859) },
        altText: { title: "df.head()", description: "First five rows of the dataset", name: "df_head" } }),
    ] })] })] }),
  ]),
];

// ---------------------------------------------------------------- Part 4
const part4 = [
  heading("4. Proposed methodology and technical plan"),
  table([2700, 7380], ["Pipeline stage", "Planned action / justification"], [
    ["Acquisition and understanding",
     "Done: loaded the CSV with pandas and checked shape, columns, codes and class counts against the UCI variable table and BRFSS 2015 codebook (src/inspect_data.py). The README records the file's SHA256 hash so all members use the same file."],
    ["Cleaning and preparation",
     "Cast floats to integers; no imputation or code fixes are needed. Keep duplicates by default and rerun the final comparison without them, since removal deletes 11.07% of class 0 but only 0.04% of prediabetes. Keep high BMI values unless EDA shows entry errors; tree splits are thresholds, so extreme values have little pull."],
    ["EDA and feature engineering",
     "On training data only: target distribution, each of the five indicators by class (rates for binary fields and Age bands, distributions for BMI), and associations across all 21 fields. Trees need no scaling or one hot encoding, so ordinal codes (Age, GenHlth, Education, Income) stay as ordered integers."],
    ["Models and validation",
     "One stratified 80/20 train/test split (seed 4020) made before EDA. Baseline: majority class classifier (macro F1 about 0.30). Stronger model: decision tree with max_depth, min_samples_leaf and class_weight tuned by 5 fold stratified cross validation on the training set, scored by macro F1. Both feature sets use the same split, folds, seed and search grid. The five indicators were fixed in Part 1 before modelling, so the test set plays no role in selection."],
    ["Evaluation and error analysis",
     "Each tuned model is scored once on the test set: macro F1, the gap between the 21 and five indicator models against the 0.03 target with a bootstrap 95% interval, per class precision, recall and F1, and confusion matrices. Error analysis covers how prediabetes is misclassified, error rates by Sex, Age band and Income, and scores on test rows with no exact copy in training."],
    ["Interactive demonstration",
     "A Jupyter notebook that reruns the pipeline from the raw CSV with a fixed seed, shows key EDA plots and test results, and lets a user enter the five indicators through widgets to see the predicted class, class probabilities and the tree's decision path."],
  ]),
];

const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: SZ } } } },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1080, bottom: 1080, left: 1080, right: 1080 } } },
    children: [...part3, ...part4],
  }],
});
Packer.toBuffer(doc).then((b) => fs.writeFileSync(process.argv[2], b));
