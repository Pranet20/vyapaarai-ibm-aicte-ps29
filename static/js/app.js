// VyapaarAI Enterprise Frontend Controller

let currentLang = "hi";
let activeVendorId = "vendor_pune_ramesh";
let allVendors = [];
let currentAgentResponse = null;
let currentPricingData = null;
let leafletMap = null;
let vendorMapMarker = null;
let zoneLayers = [];
let isAudioSpeaking = false;
let selectedProductImageUrl = "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=400&q=80";

const PRODUCT_PRESET_IMAGES = {
  apple: "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=400&q=80",
  banana: "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=400&q=80",
  mango: "https://images.unsplash.com/photo-1553279768-865429fa0078?auto=format&fit=crop&w=400&q=80",
  orange: "https://images.unsplash.com/photo-1582979512210-99b6a53386f9?auto=format&fit=crop&w=400&q=80",
  tomato: "https://images.unsplash.com/photo-1592924357228-91a4daadcfea?auto=format&fit=crop&w=400&q=80",
  onion: "https://images.unsplash.com/photo-1508747703725-719777637510?auto=format&fit=crop&w=400&q=80",
  potato: "https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=400&q=80",
  lemon: "https://images.unsplash.com/photo-1533038590840-1cde6e668a91?auto=format&fit=crop&w=400&q=80",
  flower: "https://images.unsplash.com/photo-1599785209707-a456fc1337bb?auto=format&fit=crop&w=400&q=80",
  chai: "https://images.unsplash.com/photo-1576092768241-dec231879fc3?auto=format&fit=crop&w=400&q=80",
  chaat: "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=400&q=80",
  veggies: "https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=400&q=80"
};

document.addEventListener("DOMContentLoaded", async () => {
  if (window.lucide) window.lucide.createIcons();
  
  const dateInput = document.getElementById("ledger-date");
  if (dateInput) dateInput.value = new Date().toISOString().split("T")[0];

  await loadAllVendors();
  applyLanguage(currentLang);
  await executeAgentAnalysis();
});

// -------------------------------------------------------------
// Language & Full UI Localization Engine
// -------------------------------------------------------------
function changeLanguage(langKey) {
  currentLang = langKey;
  applyLanguage(langKey);
  executeAgentAnalysis();
}

function applyLanguage(langKey) {
  document.documentElement.lang = langKey;
  const dict = (window.I18N && window.I18N[langKey]) ? window.I18N[langKey] : window.I18N["en"];
  if (!dict) return;

  const appTitle = document.getElementById("app-title-text");
  if (appTitle) appTitle.innerText = dict.title;
  const appBadge = document.getElementById("app-badge-text");
  if (appBadge) appBadge.innerText = dict.badge;

  const heroTitle = document.getElementById("hero-title");
  if (heroTitle) heroTitle.innerHTML = `<span>${dict.hero_title}</span>`;
  const heroDesc = document.getElementById("hero-desc");
  if (heroDesc) heroDesc.innerText = dict.hero_desc;

  const lblV = document.getElementById("lbl-vendor-name");
  if (lblV) lblV.innerText = dict.vendor_label;
  const lblC = document.getElementById("lbl-commodity");
  if (lblC) lblC.innerText = dict.commodity_label;
  const lblL = document.getElementById("lbl-location");
  if (lblL) lblL.innerText = dict.location_label;
  const queryBox = document.getElementById("input-query");
  if (queryBox) queryBox.placeholder = dict.search_placeholder;

  const btnSubmitText = document.getElementById("btn-submit-text");
  if (btnSubmitText) btnSubmitText.innerText = dict.run_agent;
  const voiceListenText = document.getElementById("voice-listening-text");
  if (voiceListenText) voiceListenText.innerText = dict.listening;
  const voiceStopText = document.getElementById("voice-stop-text");
  if (voiceStopText) voiceStopText.innerText = dict.stop;
  const addVendorBtnText = document.getElementById("add-vendor-btn-text");
  if (addVendorBtnText) addVendorBtnText.innerText = dict.add_vendor_btn;

  const tabR = document.getElementById("tab-title-roadmap");
  if (tabR) tabR.innerText = dict.tab_roadmap;
  const tabS = document.getElementById("tab-title-store");
  if (tabS) tabS.innerText = dict.tab_store;
  const tabM = document.getElementById("tab-title-mandi");
  if (tabM) tabM.innerText = dict.tab_mandi;
  const tabMkt = document.getElementById("tab-title-marketing");
  if (tabMkt) tabMkt.innerText = dict.tab_marketing;
  const tabSch = document.getElementById("tab-title-schemes");
  if (tabSch) tabSch.innerText = dict.tab_schemes;
  const tabMap = document.getElementById("tab-title-map");
  if (tabMap) tabMap.innerText = dict.tab_map;
  const tabLed = document.getElementById("tab-title-ledger");
  if (tabLed) tabLed.innerText = dict.tab_ledger;

  const ondcHead = document.getElementById("ondc-store-heading");
  if (ondcHead) ondcHead.innerText = dict.ondc_title;
  const ondcSub = document.getElementById("ondc-store-sub");
  if (ondcSub) ondcSub.innerText = dict.ondc_subtitle;
  const addProdText = document.getElementById("btn-add-product-text");
  if (addProdText) addProdText.innerText = dict.add_product;
  const printText = document.getElementById("btn-print-text");
  if (printText) printText.innerText = dict.print_btn;
  const audioText = document.getElementById("btn-audio-text");
  if (audioText && !isAudioSpeaking) audioText.innerText = dict.listen_audio;

  if (window.lucide) window.lucide.createIcons();
}

// -------------------------------------------------------------
// Multi-Vendor Management
// -------------------------------------------------------------
async function loadAllVendors() {
  try {
    const res = await fetch("/api/vendors");
    if (res.ok) {
      allVendors = await res.json();
      populateVendorSelector();
      selectVendorById(activeVendorId, false);
    }
  } catch (e) {
    console.error("Failed to load vendors:", e);
  }
}

function populateVendorSelector() {
  const sel = document.getElementById("vendor-selector");
  if (!sel) return;
  sel.innerHTML = allVendors.map(v => `
    <option value="${v.id}" ${v.id === activeVendorId ? "selected" : ""}>
      🏪 ${v.name} (${v.city || 'Market'})
    </option>
  `).join("");
}

function onVendorSelect(vendorId) {
  selectVendorById(vendorId, true);
}

function selectVendorById(vendorId, triggerRun = true) {
  activeVendorId = vendorId;
  const vendor = allVendors.find(v => v.id === vendorId) || allVendors[0];
  if (!vendor) return;

  document.getElementById("input-vendor-name").value = vendor.name;
  document.getElementById("input-commodity").value = vendor.commodity;
  document.getElementById("input-location").value = vendor.location;

  document.getElementById("bar-vendor-name").innerText = vendor.name;
  document.getElementById("bar-vendor-category").innerText = vendor.category || "Fresh Produce";
  document.getElementById("bar-vendor-rating").innerText = vendor.rating || 4.8;
  document.getElementById("bar-vendor-location").innerHTML = `<i data-lucide="map-pin" class="w-3 h-3 inline"></i> ${vendor.location}`;
  document.getElementById("bar-vendor-upi").innerText = vendor.upi_id;
  document.getElementById("bar-vendor-target").innerText = `₹${(vendor.daily_target_revenue || 3500).toLocaleString()}`;

  const sel = document.getElementById("vendor-selector");
  if (sel) sel.value = vendor.id;

  renderVisualStorefront(vendor);
  renderLedgerTable(vendor);
  updateMapPosition(vendor);

  if (window.lucide) window.lucide.createIcons();
  if (triggerRun) {
    executeAgentAnalysis();
  }
}

// -------------------------------------------------------------
// Visual ONDC Storefront
// -------------------------------------------------------------
function renderVisualStorefront(vendor) {
  const grid = document.getElementById("ondc-products-grid");
  if (!grid) return;

  const items = vendor.items || [];
  if (items.length === 0) {
    grid.innerHTML = `<div class="col-span-4 py-8 text-center text-slate-400 text-xs">No products in storefront yet. Click "+ Add Product / Item" to create your catalog!</div>`;
    return;
  }

  grid.innerHTML = items.map(itm => `
    <div class="bg-white border ${itm.in_stock ? 'border-slate-200 shadow-xs' : 'border-slate-200 opacity-60'} rounded-2xl overflow-hidden flex flex-col justify-between hover:shadow-md transition">
      <div class="h-36 w-full overflow-hidden relative bg-slate-100">
        <img src="${itm.image || 'https://images.unsplash.com/photo-1610348725531-843dff563e2c?auto=format&fit=crop&w=400&q=80'}" alt="${itm.name}" class="w-full h-full object-cover">
        <span class="absolute top-2 right-2 text-[10px] font-bold px-2 py-0.5 rounded-full ${itm.in_stock ? 'bg-emerald-500 text-white' : 'bg-red-500 text-white'}">
          ${itm.in_stock ? '● In Stock' : '✕ Out of Stock'}
        </span>
      </div>

      <div class="p-4 space-y-2 flex-1 flex flex-col justify-between">
        <div>
          <h4 class="font-bold text-sm text-slate-900 line-clamp-1">${itm.name}</h4>
          <p class="text-xs text-slate-500">${vendor.category || 'Fresh Produce'}</p>
        </div>

        <div class="flex items-center justify-between pt-2 border-t border-slate-100">
          <div>
            <span class="text-xs text-slate-400 font-medium">ONDC Price</span>
            <p class="font-extrabold text-base text-indigo-900">₹${itm.price} <span class="text-xs font-normal text-slate-500">/ ${itm.unit || 'Kg'}</span></p>
          </div>
          
          <div class="flex items-center space-x-1">
            <button onclick="toggleProductStock('${itm.id}')" class="p-1.5 rounded-lg border border-slate-200 hover:bg-slate-100 text-slate-700 text-xs font-semibold" title="Toggle Stock Availability">
              <i data-lucide="refresh-cw" class="w-3.5 h-3.5"></i>
            </button>
            <button onclick="deleteProduct('${itm.id}')" class="p-1.5 rounded-lg border border-red-200 hover:bg-red-50 text-red-600 text-xs" title="Remove Item">
              <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
            </button>
          </div>
        </div>
      </div>
    </div>
  `).join("");

  if (window.lucide) window.lucide.createIcons();
}

async function toggleProductStock(itemId) {
  try {
    const res = await fetch(`/api/vendors/${activeVendorId}/products/${itemId}/toggle`, { method: "POST" });
    if (res.ok) await loadAllVendors();
  } catch (e) {
    console.error(e);
  }
}

async function deleteProduct(itemId) {
  if (!confirm("Remove this item from your ONDC storefront?")) return;
  try {
    const res = await fetch(`/api/vendors/${activeVendorId}/products/${itemId}`, { method: "DELETE" });
    if (res.ok) await loadAllVendors();
  } catch (e) {
    console.error(e);
  }
}

// -------------------------------------------------------------
// Product Photo Upload & Preset Selector
// -------------------------------------------------------------
function selectProductPresetPhoto(type) {
  const url = PRODUCT_PRESET_IMAGES[type] || PRODUCT_PRESET_IMAGES["apple"];
  selectedProductImageUrl = url;
  const preview = document.getElementById("product-preview-img");
  if (preview) preview.src = url;
}

function handleProductImageUpload(event) {
  const file = event.target.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = function(e) {
    selectedProductImageUrl = e.target.result;
    const preview = document.getElementById("product-preview-img");
    if (preview) preview.src = selectedProductImageUrl;
  };
  reader.readAsDataURL(file);
}

// -------------------------------------------------------------
// Scanner & UPI Management
// -------------------------------------------------------------
function openEditScannerModal() {
  const vendor = allVendors.find(v => v.id === activeVendorId);
  if (!vendor) return;
  document.getElementById("edit-scanner-name").value = vendor.name;
  document.getElementById("edit-scanner-vpa").value = vendor.upi_id;
  document.getElementById("edit-scanner-amount").value = "";
  document.getElementById("modal-edit-scanner").classList.remove("hidden");
}

function closeEditScannerModal() {
  document.getElementById("modal-edit-scanner").classList.add("hidden");
}

async function saveScannerChanges() {
  const vpa = document.getElementById("edit-scanner-vpa").value.trim();
  const name = document.getElementById("edit-scanner-name").value.trim();
  const amountVal = parseFloat(document.getElementById("edit-scanner-amount").value);
  const amount = isNaN(amountVal) ? null : amountVal;

  if (!vpa) {
    alert("Please enter a valid UPI VPA address (e.g. vendor@upi).");
    return;
  }

  try {
    const res = await fetch("/api/generate-qr", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ upi_id: vpa, vendor_name: name, amount: amount })
    });
    if (res.ok) {
      const qrData = await res.json();
      document.getElementById("qr-vendor-title").innerText = qrData.vendor_name;
      document.getElementById("qr-vpa-text").innerText = qrData.vpa;
      document.getElementById("qr-image-display").src = qrData.qr_base64;
      document.getElementById("bar-vendor-upi").innerText = qrData.vpa;

      const vendor = allVendors.find(v => v.id === activeVendorId);
      if (vendor) vendor.upi_id = qrData.vpa;

      closeEditScannerModal();
    }
  } catch (e) {
    console.error(e);
  }
}

function handleScannerUpload(event) {
  const file = event.target.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = function(e) {
    const qrImg = document.getElementById("qr-image-display");
    if (qrImg) qrImg.src = e.target.result;
    alert("Custom Merchant Scanner Photo uploaded and updated on Standee!");
  };
  reader.readAsDataURL(file);
}

function deleteCustomScanner() {
  if (!confirm("Reset scanner to default merchant UPI QR?")) return;
  const vendor = allVendors.find(v => v.id === activeVendorId);
  const vpa = vendor ? vendor.upi_id : "vendor@upi";
  const name = vendor ? vendor.name : "Street Vendor";
  saveScannerChangesDirect(vpa, name);
}

async function saveScannerChangesDirect(vpa, name) {
  try {
    const res = await fetch("/api/generate-qr", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ upi_id: vpa, vendor_name: name })
    });
    if (res.ok) {
      const qrData = await res.json();
      document.getElementById("qr-vendor-title").innerText = qrData.vendor_name;
      document.getElementById("qr-vpa-text").innerText = qrData.vpa;
      document.getElementById("qr-image-display").src = qrData.qr_base64;
    }
  } catch (e) {}
}

// -------------------------------------------------------------
// Audio & Voice Controls
// -------------------------------------------------------------
function playOrPauseAudio() {
  if (!currentAgentResponse || !currentAgentResponse.agent_roadmap) return;
  const btn = document.getElementById("btn-audio-play");
  const audioText = document.getElementById("btn-audio-text");

  if (window.voiceEngine.isSpeaking && !window.voiceEngine.isPaused) {
    window.voiceEngine.pauseSpeaking();
    audioText.innerText = "Resume Audio";
    btn.classList.remove("bg-red-600");
    btn.classList.add("bg-amber-600");
    isAudioSpeaking = false;
  } else if (window.voiceEngine.isPaused) {
    window.voiceEngine.resumeSpeaking();
    audioText.innerText = "Speaking...";
    btn.classList.remove("bg-amber-600");
    btn.classList.add("bg-red-600");
    isAudioSpeaking = true;
  } else {
    audioText.innerText = "Speaking...";
    btn.classList.remove("bg-blue-600");
    btn.classList.add("bg-red-600");
    isAudioSpeaking = true;

    window.voiceEngine.speak(
      currentAgentResponse.agent_roadmap,
      currentLang,
      () => {},
      () => {
        audioText.innerText = "Listen Audio";
        btn.classList.remove("bg-red-600", "bg-amber-600");
        btn.classList.add("bg-blue-600");
        isAudioSpeaking = false;
      }
    );
  }
}

function stopAudio() {
  window.voiceEngine.stopSpeaking();
  const btn = document.getElementById("btn-audio-play");
  const audioText = document.getElementById("btn-audio-text");
  audioText.innerText = "Listen Audio";
  btn.classList.remove("bg-red-600", "bg-amber-600");
  btn.classList.add("bg-blue-600");
  isAudioSpeaking = false;
}

function setAudioSpeed(rate) {
  window.voiceEngine.setRate(parseFloat(rate));
}

// -------------------------------------------------------------
// Voice Input
// -------------------------------------------------------------
function toggleVoiceInput() {
  const banner = document.getElementById("voice-listening-banner");
  const micBtn = document.getElementById("btn-mic");

  if (window.voiceEngine.isRecording) {
    window.voiceEngine.stopListening();
    banner.classList.add("hidden");
    banner.classList.remove("flex");
    micBtn.classList.remove("bg-red-500", "text-white", "pulse-mic");
  } else {
    window.voiceEngine.startListening(
      currentLang,
      (transcript, isFinal) => {
        document.getElementById("input-query").value = transcript;
        if (isFinal) {
          window.voiceEngine.stopListening();
          banner.classList.add("hidden");
          banner.classList.remove("flex");
          micBtn.classList.remove("bg-red-500", "text-white", "pulse-mic");
          executeAgentAnalysis();
        }
      },
      () => {
        banner.classList.remove("hidden");
        banner.classList.add("flex");
        micBtn.classList.add("bg-red-500", "text-white", "pulse-mic");
      },
      () => {
        banner.classList.add("hidden");
        banner.classList.remove("flex");
        micBtn.classList.remove("bg-red-500", "text-white", "pulse-mic");
      },
      (err) => {
        banner.classList.add("hidden");
        banner.classList.remove("flex");
        micBtn.classList.remove("bg-red-500", "text-white", "pulse-mic");
      }
    );
  }
}

// -------------------------------------------------------------
// Agent Execution
// -------------------------------------------------------------
async function executeAgentAnalysis() {
  const vendorName = document.getElementById("input-vendor-name").value.trim() || "Ramesh Fruit Corner";
  const commodity = document.getElementById("input-commodity").value.trim() || "Apple";
  const location = document.getElementById("input-location").value.trim() || "Camp Area, Pune";
  const query = document.getElementById("input-query").value.trim() || `I sell ${commodity} in ${location}. Guide me on loan and online selling.`;

  const btnSubmit = document.getElementById("btn-submit");
  const statusBadge = document.getElementById("workflow-status-badge");
  
  btnSubmit.disabled = true;
  btnSubmit.innerHTML = `<i data-lucide="loader-2" class="w-4 h-4 animate-spin"></i><span>Analyzing...</span>`;
  statusBadge.innerText = "IBM Granite Orchestrator Running...";
  statusBadge.className = "text-xs px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-800 font-semibold animate-pulse";
  if (window.lucide) window.lucide.createIcons();

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query: query,
        commodity: commodity,
        location: location,
        vendor_name: vendorName,
        language: currentLang,
        upi_id: `${vendorName.toLowerCase().replace(/\s+/g, '')}@upi`
      })
    });

    if (!response.ok) throw new Error(`Server returned status ${response.status}`);

    const data = await response.json();
    currentAgentResponse = data;
    renderAgentResults(data);

    statusBadge.innerText = data.model_metadata?.status === "LIVE_INFERENCE" ? "IBM Granite · Live" : "Local simulation";
    statusBadge.className = "text-xs px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800 font-semibold";
  } catch (err) {
    console.error("Agent execution error:", err);
    document.getElementById("agent-roadmap-output").innerHTML = `
      <div class="p-4 bg-red-50 text-red-700 rounded-xl border border-red-200 text-xs">
        <p class="font-bold">Execution Error: ${err.message}</p>
      </div>
    `;
    statusBadge.innerText = "Error";
    statusBadge.className = "text-xs px-2.5 py-0.5 rounded-full bg-red-100 text-red-800 font-semibold";
  } finally {
    btnSubmit.disabled = false;
    btnSubmit.innerHTML = `<i data-lucide="sparkles" class="w-4 h-4"></i><span id="btn-submit-text">${(window.I18N && window.I18N[currentLang]) ? window.I18N[currentLang].run_agent : 'Run Agent'}</span>`;
    if (window.lucide) window.lucide.createIcons();
  }
}

function renderAgentResults(data) {
  const roadmapDiv = document.getElementById("agent-roadmap-output");
  if (data.agent_roadmap) {
    roadmapDiv.style.whiteSpace = "pre-wrap";
    roadmapDiv.textContent = data.agent_roadmap;
  }

  const citationsBox = document.getElementById("rag-citations-box");
  const citationsList = document.getElementById("rag-citations-list");
  if (data.rag_citations && data.rag_citations.length > 0) {
    citationsBox.classList.remove("hidden");
    citationsList.innerHTML = data.rag_citations.map(c => `
      <div class="p-2.5 bg-slate-50 border border-slate-200 rounded-lg">
        <span class="font-bold text-slate-700 uppercase">[${c.source}]</span>
        <p class="text-slate-600 mt-0.5">${c.text.substring(0, 180)}...</p>
      </div>
    `).join("");
  }

  if (data.mandi_intelligence) {
    currentPricingData = data.mandi_intelligence;
    document.getElementById("mandi-commodity-title").innerText = `${data.mandi_intelligence.commodity} Mandi Benchmark`;
    document.getElementById("mandi-location-badge").innerText = data.mandi_intelligence.market_name;
    document.getElementById("mandi-min-rate").innerText = `₹${data.mandi_intelligence.wholesale_rates.min}`;
    document.getElementById("mandi-modal-rate").innerText = `₹${data.mandi_intelligence.wholesale_rates.modal}`;
    document.getElementById("mandi-max-rate").innerText = `₹${data.mandi_intelligence.wholesale_rates.max}`;
    updatePricingCalculations();
  }

  if (data.marketing_pack) {
    const qr = data.marketing_pack.upi_qr;
    const promo = data.marketing_pack.promo_text;

    document.getElementById("qr-vendor-title").innerText = qr.vendor_name;
    document.getElementById("qr-vpa-text").innerText = qr.vpa;
    document.getElementById("qr-image-display").src = qr.qr_base64;

    document.getElementById("promo-headline").innerText = promo.headline;
    document.getElementById("promo-body").innerText = promo.body;
    document.getElementById("promo-hashtags").innerText = promo.hashtags;
  }
}

function updatePricingCalculations() {
  if (!currentPricingData) return;

  const spoilage = parseFloat(document.getElementById("spoilage-slider").value);
  document.getElementById("spoilage-val").innerText = `${spoilage}%`;

  const wholesaleModal = currentPricingData.wholesale_rates.modal;
  const unit = currentPricingData.wholesale_rates.unit || "Kg";

  const effectiveCost = wholesaleModal * (1 + (spoilage / 100));
  const markupPct = 35;
  const recommendedRetail = effectiveCost * (1 + (markupPct / 100));
  const profitPerUnit = recommendedRetail - effectiveCost;
  const netMargin = (profitPerUnit / recommendedRetail) * 100;
  const eveningClearance = effectiveCost * 1.05;

  document.getElementById("effective-cost-text").innerText = `Effective Cost: ₹${effectiveCost.toFixed(2)}`;
  document.getElementById("recommended-retail-price").innerText = `₹${recommendedRetail.toFixed(2)}`;
  document.getElementById("retail-range-text").innerText = `₹${(recommendedRetail * 0.95).toFixed(0)} - ₹${(recommendedRetail * 1.08).toFixed(0)} / ${unit}`;
  document.getElementById("net-margin-val").innerText = `${netMargin.toFixed(1)}%`;
  document.getElementById("net-profit-unit").innerText = `₹${profitPerUnit.toFixed(2)}`;
  document.getElementById("evening-price-val").innerText = `₹${eveningClearance.toFixed(2)}`;
}

// -------------------------------------------------------------
// Geo Vending Map
// -------------------------------------------------------------
async function initVendingMap() {
  const container = document.getElementById("vending-map-container");
  if (container && !window.L) {
    container.textContent = "Map unavailable. Reconnect and reload to see vending zones.";
    return;
  }
  if (!container) return;

  if (leafletMap) {
    leafletMap.invalidateSize();
    return;
  }

  const vendor = allVendors.find(v => v.id === activeVendorId) || allVendors[0];
  const centerLat = vendor ? (vendor.lat || 18.5204) : 18.5204;
  const centerLng = vendor ? (vendor.lng || 73.8567) : 73.8567;

  leafletMap = L.map("vending-map-container", {
    center: [centerLat, centerLng],
    zoom: 13,
    scrollWheelZoom: true
  });

  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: "© OpenStreetMap"
  }).addTo(leafletMap);

  try {
    const res = await fetch("/api/zones");
    if (res.ok) {
      const zones = await res.json();
      zones.forEach(z => {
        const circle = L.circle([z.lat, z.lng], {
          color: z.color,
          fillColor: z.color,
          fillOpacity: 0.35,
          radius: z.type === "NO_VENDING_ZONE" ? 400 : 700
        }).addTo(leafletMap);

        circle.bindPopup(`
          <div style="font-size: 11px; font-family: Inter, sans-serif;">
            <strong style="color: ${z.color};">${z.name}</strong><br/>
            <strong>Zone Status:</strong> ${z.status}<br/>
            <strong>Permitted Timings:</strong> ${z.timing}<br/>
            <strong>Capacity:</strong> ${z.capacity}
          </div>
        `);
      });
    }
  } catch (e) {
    console.warn("Zone load error:", e);
  }

  updateMapPosition(vendor);
}

function updateMapPosition(vendor) {
  if (!leafletMap || !vendor) return;

  const lat = vendor.lat || 18.5204;
  const lng = vendor.lng || 73.8567;

  if (vendorMapMarker) {
    leafletMap.removeLayer(vendorMapMarker);
  }

  const customIcon = L.divIcon({
    className: "custom-pin",
    html: `<div style="background-color: #0f62fe; color: white; border-radius: 9999px; padding: 6px; border: 2px solid white; box-shadow: 0 4px 6px rgba(0,0,0,0.3); text-align: center; font-size: 14px;">🏪</div>`,
    iconSize: [32, 32],
    iconAnchor: [16, 16]
  });

  vendorMapMarker = L.marker([lat, lng], { icon: customIcon }).addTo(leafletMap);
  vendorMapMarker.bindPopup(`
    <div style="font-size: 11px; font-family: Inter, sans-serif;">
      <strong>🏪 ${vendor.name}</strong><br/>
      ${vendor.commodity}<br/>
      <em>${vendor.location}</em>
    </div>
  `).openPopup();

  leafletMap.panTo([lat, lng]);
}

// -------------------------------------------------------------
// Daily Profit Ledger
// -------------------------------------------------------------
function renderLedgerTable(vendor) {
  const tbody = document.getElementById("ledger-table-body");
  if (!tbody) return;

  const ledger = vendor.ledger || [];
  if (ledger.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" class="text-center py-6 text-slate-400">No sales recorded yet. Click "+ Record Daily Entry" to add daily earnings.</td></tr>`;
    return;
  }

  tbody.innerHTML = ledger.map(entry => `
    <tr class="hover:bg-slate-50 transition">
      <td class="p-3 font-semibold text-slate-800">${entry.date}</td>
      <td class="p-3 text-slate-600">₹${entry.wholesale_cost.toLocaleString()}</td>
      <td class="p-3 text-slate-900 font-bold">₹${entry.sales_revenue.toLocaleString()}</td>
      <td class="p-3 text-red-600">₹${entry.spoilage_loss.toLocaleString()}</td>
      <td class="p-3 text-right font-extrabold text-emerald-600">₹${entry.net_profit.toLocaleString()}</td>
    </tr>
  `).join("");
}

// -------------------------------------------------------------
// Modals
// -------------------------------------------------------------
function openAddProductModal() {
  selectedProductImageUrl = PRODUCT_PRESET_IMAGES["apple"];
  const preview = document.getElementById("product-preview-img");
  if (preview) preview.src = selectedProductImageUrl;
  document.getElementById("modal-add-product").classList.remove("hidden");
}
function closeAddProductModal() { document.getElementById("modal-add-product").classList.add("hidden"); }

async function submitNewProduct() {
  const name = document.getElementById("new-item-name").value.trim();
  const price = parseFloat(document.getElementById("new-item-price").value);
  const unit = document.getElementById("new-item-unit").value;

  if (!name || isNaN(price)) {
    alert("Please enter a valid product name and price.");
    return;
  }

  try {
    const res = await fetch(`/api/vendors/${activeVendorId}/products`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, price, unit, in_stock: true, image: selectedProductImageUrl })
    });
    if (res.ok) {
      closeAddProductModal();
      document.getElementById("new-item-name").value = "";
      document.getElementById("new-item-price").value = "";
      await loadAllVendors();
    }
  } catch (e) {
    console.error(e);
  }
}

function openAddVendorModal() { document.getElementById("modal-add-vendor").classList.remove("hidden"); }
function closeAddVendorModal() { document.getElementById("modal-add-vendor").classList.add("hidden"); }

async function submitNewVendor() {
  const name = document.getElementById("new-vendor-name").value.trim();
  const owner = document.getElementById("new-vendor-owner").value.trim();
  const commodity = document.getElementById("new-vendor-commodity").value.trim();
  const category = document.getElementById("new-vendor-category").value;
  const location = document.getElementById("new-vendor-location").value.trim();

  if (!name || !commodity || !location) {
    alert("Please fill all required vendor details.");
    return;
  }

  try {
    const res = await fetch("/api/vendors", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, owner, commodity, category, location, city: location.split(",")[0] })
    });
    if (res.ok) {
      const created = await res.json();
      closeAddVendorModal();
      await loadAllVendors();
      selectVendorById(created.id, true);
    }
  } catch (e) {
    console.error(e);
  }
}

function openRecordSaleModal() { document.getElementById("modal-record-sale").classList.remove("hidden"); }
function closeRecordSaleModal() { document.getElementById("modal-record-sale").classList.add("hidden"); }

async function submitLedgerEntry() {
  const save = document.getElementById("ledger-save");
  if (save.disabled) return;
  const feedback = document.getElementById("ledger-feedback");
  const date = document.getElementById("ledger-date").value || "Today";
  const fields = ["cost", "revenue", "spoilage"].map(key => document.getElementById("ledger-" + key));
  const amounts = fields.map(input => Number(input.value));
  if (fields.every(input => input.value === "") ||
      fields.some((input, i) => !input.validity.valid || !Number.isFinite(amounts[i]) || amounts[i] < 0)) {
    feedback.textContent = "Enter at least one amount. Use zero or a positive number.";
    return;
  }

  const vendorId = activeVendorId;
  const label = save.textContent;
  save.disabled = true;
  save.textContent = "Saving…";
  feedback.textContent = "";
  try {
    const res = await fetch(`/api/vendors/${vendorId}/ledger`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ date, wholesale_cost: amounts[0], sales_revenue: amounts[1], spoilage_loss: amounts[2] })
    });
    if (!res.ok) {
      feedback.textContent = "Could not save. Check the vendor and amounts.";
      return;
    }
    closeRecordSaleModal();
    fields.forEach(input => { input.value = ""; });
    await loadAllVendors();
  } catch {
    feedback.textContent = "Save status unknown. Check the ledger before retrying.";
  } finally {
    save.disabled = false;
    save.textContent = label;
  }
}

// -------------------------------------------------------------
// Tab Switching
// -------------------------------------------------------------
function switchTab(tabId) {
  const tabs = ["roadmap", "store", "mandi", "marketing", "schemes", "map", "ledger"];
  tabs.forEach(t => {
    const content = document.getElementById(`tab-content-${t}`);
    const btn = document.getElementById(`tab-btn-${t}`);
    if (content) content.classList.add("hidden");
    if (btn) {
      btn.classList.remove("bg-blue-600", "text-white");
      btn.classList.add("text-slate-600", "hover:bg-slate-100");
    }
  });

  const activeContent = document.getElementById(`tab-content-${tabId}`);
  const activeBtn = document.getElementById(`tab-btn-${tabId}`);
  if (activeContent) activeContent.classList.remove("hidden");
  if (activeBtn) {
    activeBtn.classList.remove("text-slate-600", "hover:bg-slate-100");
    activeBtn.classList.add("bg-blue-600", "text-white");
  }

  if (tabId === "map") {
    setTimeout(() => {
      initVendingMap();
      if (leafletMap) leafletMap.invalidateSize();
    }, 200);
  }

  if (window.lucide) window.lucide.createIcons();
}

function printStandee() {
  window.print();
}

function copyPromoText() {
  const headline = document.getElementById("promo-headline").innerText;
  const body = document.getElementById("promo-body").innerText;
  const hashtags = document.getElementById("promo-hashtags").innerText;
  const fullText = `${headline}\n\n${body}\n\n${hashtags}`;
  
  navigator.clipboard.writeText(fullText).then(() => {
    alert("WhatsApp promotional message copied to clipboard!");
  });
}
