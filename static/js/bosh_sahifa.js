    // Ma'lumotlar bazasi
    const vineRecords = [
        { name: "Husayni", totalHa: 32, totalTon: 480, avgPrice: 52000, color: "#d4af37", icon: "fa-grape" },
        { name: "Taifi", totalHa: 28, totalTon: 448, avgPrice: 49500, color: "#b88b40", icon: "fa-wine-bottle" },
        { name: "Kishmish", totalHa: 24, totalTon: 408, avgPrice: 54500, color: "#6fbf4c", icon: "fa-apple-alt" },
        { name: "Rizamat", totalHa: 16, totalTon: 244, avgPrice: 58000, color: "#e8a735", icon: "fa-tree" }
    ];

    const gardeners = [
        { name: "Akromjon Aliyev", vine: "Husayni", area: 12, harvest: 180, share25: 45 },
        { name: "Sardor Rahimov", vine: "Taifi", area: 10, harvest: 160, share25: 40 },
        { name: "Jamshid Karimov", vine: "Kishmish", area: 14, harvest: 238, share25: 59.5 },
        { name: "Ulugbek Nazarov", vine: "Husayni", area: 8, harvest: 120, share25: 30 },
        { name: "Dilshod Tursunov", vine: "Rizamat", area: 9, harvest: 137, share25: 34.25 },
        { name: "Bekzod Mamadaliyev", vine: "Taifi", area: 7, harvest: 112, share25: 28 },
        { name: "Farhod Murodov", vine: "Kishmish", area: 6, harvest: 102, share25: 25.5 },
        { name: "Alisher Boboyev", vine: "Rizamat", area: 7, harvest: 107, share25: 26.75 }
    ];

    // Uzum navlari kartalarini render qilish
    function renderVineRecords() {
        const container = document.getElementById('recordsGrid');
        if (!container) return;
        
        container.innerHTML = vineRecords.map(vine => `
            <div class="record-card">
                <div class="record-header">
                    <span class="record-type">${vine.name}</span>
                    <i class="fas ${vine.icon} record-icon"></i>
                </div>
                <div class="record-detail">
                    <span class="detail-label"><i class="fas fa-ruler-combined"></i> Umumiy maydon</span>
                    <span class="detail-value">${vine.totalHa} gektar</span>
                </div>
                <div class="record-detail">
                    <span class="detail-label"><i class="fas fa-weight-hanging"></i> Yillik hosil</span>
                    <span class="detail-value">${vine.totalTon} tonna</span>
                </div>
                <div class="record-detail">
                    <span class="detail-label"><i class="fas fa-chart-line"></i> O'rtacha narx</span>
                    <span class="detail-value">${vine.avgPrice.toLocaleString()} so'm/kg</span>
                </div>
                <div class="price-tag">
                    <i class="fas fa-tag"></i> Premium nav
                </div>
            </div>
        `).join('');
    }

    // Bog'bonlar jadvalini render qilish
    function renderGardeners() {
        const container = document.getElementById('gardenersList');
        if (!container) return;
        
        container.innerHTML = gardeners.map(g => `
            <div class="table-row">
                <div><i class="fas fa-user"></i> ${g.name}</div>
                <div><i class="fas fa-grape"></i> ${g.vine}</div>
                <div>${g.area} ga</div>
                <div>${g.harvest} t</div>
                <div><strong style="color:#1e562e;">${g.share25} t</strong> <span style="font-size:0.75rem;">(25%)</span></div>
            </div>
        `).join('');
    }

    // Umumiy statistikani yangilash
    function updateTotalStats() {
        const totalHa = vineRecords.reduce((sum, v) => sum + v.totalHa, 0);
        const totalTon = vineRecords.reduce((sum, v) => sum + v.totalTon, 0);
        const ownerShare = Math.round(totalTon * 0.75);
        const gardenersShare = Math.round(totalTon * 0.25);
        
        // Stat kartalarni yangilash (DOM orqali)
        const statNumbers = document.querySelectorAll('.stat-number');
        if (statNumbers.length >= 4) {
            // 100 ga yozilgan, lekin biz real maydonni ko'rsatish mumkin
            // birinchi kartada maydon
            const firstCard = statNumbers[0];
            if (firstCard && firstCard.innerText === '100 ga') {
                // aslida 100 ga loyiha, qoldiramiz
            }
            // ikkinchi kartada umumiy hosil
            if (statNumbers[1]) statNumbers[1].innerText = totalTon.toLocaleString() + ' t';
        }
    }

    // Sahifa yuklanganda
    document.addEventListener('DOMContentLoaded', () => {
        renderVineRecords();
        renderGardeners();
        updateTotalStats();
    });