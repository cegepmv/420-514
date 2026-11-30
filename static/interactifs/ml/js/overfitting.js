
document.querySelectorAll(".ml-overfitting").forEach((root) => {
  if (root.dataset.initialized) return;
  root.dataset.initialized = "true";

  const train = root.querySelector("[data-train]");
  const test = root.querySelector("[data-test]");
  const title = root.querySelector("[data-diagnosis]");
  const explanation = root.querySelector("[data-explanation]");
  const reset = root.querySelector("[data-reset]");
  const result = root.querySelector(".ml-result");

  const situations = {
    "good-good": {
      title: "Bonne généralisation",
      description:
        "Le modèle fonctionne bien sur les données " +
        "d'entraînement et de test.",
      type: "success"
    },
    "good-bad": {
      title: "Surapprentissage (Overfitting)",
      description:
        "Le modèle apprend les données d'entraînement, " +
        "mais généralise mal.",
      type: "warning"
    },
    "bad-bad": {
      title: "Sous-apprentissage (Underfitting)",
      description:
        "Le modèle ne parvient pas à apprendre " +
        "correctement les relations présentes.",
      type: "danger"
    },
    "bad-good": {
      title: "Situation à examiner",
      description:
        "Le test est meilleur que l'entraînement. " +
        "Vérifier les données et l'évaluation.",
      type: "info"
    }
  };

  function update() {
    const key = `${train.value}-${test.value}`;
    const situation = situations[key];

    title.textContent = situation.title;
    explanation.textContent = situation.description;
    result.dataset.type = situation.type;
  }

  train.addEventListener("change", update);
  test.addEventListener("change", update);

  reset.addEventListener("click", () => {
    train.value = "good";
    test.value = "good";
    update();
  });

  update();
});