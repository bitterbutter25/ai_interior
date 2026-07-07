// recommend.js — 가구 클릭 -> /recommend API 호출 -> Drawer 채우기
(function () {
  const drawerEl = document.getElementById("furnitureDrawer");
  const drawerTitle = document.getElementById("drawerTitle");
  const drawerBody = document.getElementById("drawerBody");
  const recommendUrl = document.currentScript.dataset.recommendUrl;

  if (!drawerEl) return;

  function renderLoading() {
    drawerBody.innerHTML = `<div class="drawer-loading">불러오는 중...</div>`;
  }

  function renderError(msg) {
    drawerBody.innerHTML = `<div class="drawer-loading">${msg}</div>`;
  }

  function renderItem(item) {
    const stars = "★".repeat(Math.round(item.rating)) + "☆".repeat(5 - Math.round(item.rating));

    const similarHtml = item.similar
      .map(
        (s) => `
        <div class="col-4">
          <div class="similar-thumb border d-flex flex-column align-items-center justify-content-center p-2" style="height:90px;">
            <span class="text-muted small">${s.shop}</span>
            <small class="fw-semibold">${s.price.toLocaleString()}원</small>
          </div>
        </div>`
      )
      .join("");

    drawerBody.innerHTML = `
      <div class="drawer-thumb border d-flex align-items-center justify-content-center mb-3" style="height:160px;">
        <span class="text-muted">상품 사진</span>
      </div>
      <p class="mb-1">${stars}</p>
      <p class="drawer-price fw-bold mb-4">${item.price.toLocaleString()}원</p>

      <h6 class="mb-2">비슷한 상품</h6>
      <div class="row g-2 mb-4">${similarHtml}</div>

      <button type="button" class="btn btn-dark rounded-pill w-100 buy-btn">구매하기</button>
    `;
  }

  drawerEl.addEventListener("show.bs.offcanvas", async (event) => {
    const trigger = event.relatedTarget;
    const itemId = trigger ? trigger.dataset.itemId : null;

    renderLoading();
    drawerTitle.textContent = "상품 정보";

    if (!itemId) {
      renderError("가구 정보를 찾을 수 없어요.");
      return;
    }

    try {
      const res = await fetch(`${recommendUrl}?item=${encodeURIComponent(itemId)}`);
      const data = await res.json();

      if (data.ok) {
        drawerTitle.textContent = data.item.name;
        renderItem(data.item);
      } else {
        renderError(data.error || "상품 정보를 불러오지 못했어요.");
      }
    } catch (err) {
      renderError("네트워크 오류가 발생했어요.");
    }
  });
})();
