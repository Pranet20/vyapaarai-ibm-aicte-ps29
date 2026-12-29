# VyapaarAI (HawkWise)

VyapaarAI is a multilingual assistant for Indian street vendors. A vendor can compare sample wholesale prices, plan a retail price that accounts for spoilage, manage stock, record sales and prepare a digital storefront.

Built independently by [Pranet Pallati](https://github.com/Pranet20) for IBM AICTE problem statement 29.

## Try a vendor workflow

1. Open the dashboard and choose a vendor. Ask how to price apples in Pune.
2. Compare the wholesale benchmark with the suggested selling price. The pricing tool reads bundled sample markets from [mandi_sample_data.json](data/mandi_sample_data.json). Check current local rates before pricing real stock.
3. Review the generated plan and the cited passages from the bundled policy documents. Confirm current eligibility with the relevant authority.
4. Preview a catalog, a WhatsApp promotion and a UPI QR code. Catalog generation does not publish a listing to ONDC. Verify the payment details independently.
5. Use a disposable copy of the project to try inventory or ledger edits. The app saves changes in data/vendors.json.

## Architecture

```mermaid
flowchart TD
    UI[HTML and JavaScript dashboard] --> API[FastAPI]
    API --> Store[Vendor JSON store]
    API --> Agent[Python agent router]
    Agent --> Rates[Sample mandi pricing]
    Agent --> Retrieval[Local policy text retrieval]
    Agent --> Tools[Catalog, promotion and QR tools]
    Agent --> Engine[Inference adapter]
    Engine --> IBM[IBM Granite on watsonx.ai]
    Engine --> Demo[Optional local simulator]
```

The router coordinates the tools and retrieves relevant text using local term vectors. The cloud adapter sends the assembled prompt to watsonx.ai when configured. Use fictional vendor details for demonstrations. The local simulator returns programmed responses without running model weights.

## Run locally

Use Python 3.12 and Git. From a terminal, run

```bash
git clone https://github.com/Pranet20/vyapaarai-ibm-aicte-ps29.git
cd vyapaarai-ibm-aicte-ps29
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS/Linux or `.venv\\Scripts\\Activate.ps1` in Windows PowerShell.

```bash
python -m pip install -r requirements.txt
python start.py
```

Open the [dashboard](http://127.0.0.1:8000) or [API documentation](http://127.0.0.1:8000/docs). Keep this demo on a trusted local machine. Vendor routes have no account-level access controls.

## Choose the inference mode

For the offline demo, leave IBM credentials unset. For cloud use, copy .env.example to .env in the project root and configure IBM_WATSONX_APIKEY, IBM_WATSONX_PROJECT_ID, IBM_WATSONX_URL and MODEL_ID for your IBM project. Keep .env private and restart the server after changes.

| Setting | Behavior |
| --- | --- |
| ENABLE_OFFLINE_SIMULATION=true (default) | Use the local simulator when credentials are missing, initialization fails or inference fails. |
| ENABLE_OFFLINE_SIMULATION=false | Return HTTP 503 for analysis when cloud inference is unavailable. |
| HOST, PORT, DEBUG | Configure the local server address, port and reload behavior. |

The dashboard labels each successful analysis as live or simulated. GET /api/health reports the inference mode, vendor count, market count and indexed chunks. Cloud mode reflects client initialization and the last inference outcome. Health checks do not spend tokens or verify current IBM availability. A failed request can recover on the next cloud call. After initialization failure, check configuration and restart.

## Storage and recovery

The store locks each read-modify-write operation across cooperating processes on one host, flushes a temporary file and replaces the original atomically. Keep the JSON file on local storage and back it up before editing. A missing, unreadable or malformed file returns HTTP 503. Restore a verified backup before retrying. Unknown vendors and products return HTTP 404.

The repository retains historical sample and test entries. Automated tests use temporary stores and disable live IBM credentials. The file store is intended for a local demo. Multi-host deployments need shared transactional storage.

## Tests

```bash
python -m pytest -q
git diff --exit-code -- data/vendors.json
```

GitHub Actions runs the offline suite on pull requests and pushes to main. Coverage includes pricing, retrieval, vendor operations, concurrent ledger writes, storage failures, simulation policy and mocked provider recovery. Live watsonx.ai service availability requires separate verification.

## Private operator mode

By default use only the loopback address on your own machine. To require sign-in, set a unique strong `VYAPAAR_OPERATOR_PASSWORD` in the server environment before starting, then sign in as `operator`. Never commit credentials. Serve the browser and API from the same origin. Require HTTPS outside loopback and configure proxy headers and forwarded host correctly. Always enable authentication behind a proxy.

This is one operator managing a shared set of stalls. It does not isolate independent vendor accounts. Keep it private. The language menu can be checked with `node --test tests/languages.cjs`. The offline simulator can return English text when a translation is unavailable.
