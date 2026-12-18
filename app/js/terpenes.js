// Display names and aroma words for the terpenes the build keeps.
//
// Aroma words come from Table 1 of:
//   Kaminski, Kacper Piotr, et al. "Exploring Aroma and Flavor Diversity in Cannabis sativa L.:
//   A Review of Scientific Developments and Applications." Molecules, vol. 30, no. 13, 2025,
//   p. 2784, doi:10.3390/molecules30132784. Accessed 18 Dec. 2026.
// Terpenes that table does not describe have an empty aroma list (not guessed).

export const AROMA_REFERENCE = {
  text: "Kaminski, Kacper Piotr, et al. \"Exploring Aroma and Flavor Diversity in Cannabis sativa L.: A Review of Scientific Developments and Applications.\" Molecules, vol. 30, no. 13, 2025, p. 2784. Accessed 18 Dec. 2026.",
  url: "https://doi.org/10.3390/molecules30132784",
};

export const TERPENES = {
  beta_myrcene: { name: "Myrcene", aroma: ["musky", "earthy", "fruity"] },
  d_limonene: { name: "Limonene", aroma: ["citrus", "lemon", "orange"] },
  beta_caryophyllene: { name: "β-Caryophyllene", aroma: ["spicy", "woody", "peppery"] },
  alpha_pinene: { name: "α-Pinene", aroma: ["piney", "resinous"] },
  beta_pinene: { name: "β-Pinene", aroma: ["woody", "turpentine-like"] },
  alpha_humulene: { name: "Humulene", aroma: ["earthy", "woody"] },
  linalool: { name: "Linalool", aroma: ["floral", "lavender"] },
  terpinolene: { name: "Terpinolene", aroma: ["floral", "herbal", "citrus"] },
  alpha_ocimene: { name: "α-Ocimene", aroma: ["sweet", "herbal", "woody"] },
  beta_ocimene: { name: "β-Ocimene", aroma: ["sweet", "herbal", "woody"] },
  alpha_bisabolol: { name: "Bisabolol", aroma: ["floral", "sweet"] },
  nerolidol: { name: "Nerolidol", aroma: ["woody", "citrusy"] },
  camphene: { name: "Camphene", aroma: ["earthy", "woody"] },
  delta_3_carene: { name: "δ-3-Carene", aroma: ["sweet", "cedar-like"] },
  eucalyptol: { name: "Eucalyptol", aroma: ["eucalyptus", "minty"] },
  caryophyllene_oxide: { name: "Caryophyllene oxide", aroma: [] },
  guaiol: { name: "Guaiol", aroma: [] },
  valencene: { name: "Valencene", aroma: [] },
  alpha_terpineol: { name: "α-Terpineol", aroma: [] },
  fenchol: { name: "Fenchol", aroma: [] },
  borneol: { name: "Borneol", aroma: [] },
  geraniol: { name: "Geraniol", aroma: [] },
};
