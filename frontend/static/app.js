const form = document.getElementById("rec-form");
const results = document.getElementById("results");

function getMultiSelectValues(select) {
  return Array.from(select.selectedOptions).map(o => o.value);
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  results.innerHTML = "<div class=\"loading\">Finding the best matches...</div>";

  const data = {
    product_type: form.product_type.value || null,
    skin_type: form.skin_type.value || null,
    concerns: getMultiSelectValues(form.concerns),
    budget: form.budget.value || null,
    brand: (form.brand.value || "").trim() || "No preference",
    ingredient_prefs: getMultiSelectValues(form.ingredient_prefs),
    product_name: (form.product_name.value || "").trim() || null,
    priority: form.priority.value || null,
    top_k: parseInt(form.top_k.value || "10", 10),
  };

  try {
    const res = await fetch("/api/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const json = await res.json();
    renderResults(json.recommendations || []);
  } catch (err) {
    console.error(err);
    results.innerHTML = "<div class=\"error\">Something went wrong. Please try again.</div>";
  }
});

function renderResults(items) {
  if (!items.length) {
    results.innerHTML = "<div class=\"empty\">No results. Try broadening your choices.</div>";
    return;
  }
  results.innerHTML = "";
  items.forEach(item => {
    const card = document.createElement("div");
    card.className = "card";
    const price = item.Price !== undefined ? `$${Number(item.Price).toFixed(2)}` : "—";
    const label = item.Label || "Product";

    card.innerHTML = `
      <h3>${item.Name || "Unnamed product"}</h3>
      <div class="meta">${item.Brand || "Unknown brand"} • ${label}</div>
      <div class="price">${price}</div>
      <div class="score">Match score: ${(item.score * 100).toFixed(0)}%</div>
    `;

    results.appendChild(card);
  });
}
