const incomeData = JSON.parse(
    document.getElementById("income-data").textContent
);

const expenseData = JSON.parse(
    document.getElementById("expense-data").textContent
);

const categoryData = JSON.parse(
    document.getElementById("category-data").textContent
);

const months = [...new Set([
    ...incomeData.map(item => item.month),
    ...expenseData.map(item => item.month)
])].sort();

const incomeValues = months.map(month => {
    const record = incomeData.find(item => item.month === month);
    return record ? Number(record.total) : 0;
});

const expenseValues = months.map(month => {
    const record = expenseData.find(item => item.month === month);
    return record ? Number(record.total) : 0;
});

new Chart(document.getElementById("monthlyChart"), {
    type: "bar",
    data: {
        labels: months,
        datasets: [
            {
                label: "Income",
                data: incomeValues,
                backgroundColor: "#28a745"
            },
            {
                label: "Expenses",
                data: expenseValues,
                backgroundColor: "#dc4545"
            }
        ]
    },
    options: {
        responsive: true,
        plugins: {
            legend: {
                labels: {
                    color: "#ffffff"
                }
            }
        },
        scales: {
            x: {
                ticks: { color: "#ffffff" },
                grid: { color: "#333333" }
            },
            y: {
                beginAtZero: true,
                ticks: { color: "#ffffff" },
                grid: { color: "#333333" }
            }
        }
    }
});
// Expense Category Doughnut Chart

new Chart(document.getElementById("categoryChart"), {
    type: "doughnut",
    data: {
        labels: categoryData.map(item => item.category),
        datasets: [{
            data: categoryData.map(item => Number(item.total)),
            backgroundColor: [
                "#8b5cf6",
                "#06b6d4",
                "#22c55e",
                "#f59e0b",
                "#ef4444",
                "#ec4899",
                "#64748b"
            ],
            borderWidth: 2,
            borderColor: "#191a2e",
            hoverOffset: 10
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                position: "bottom",
                labels: {
                    color: "#ffffff",
                    padding: 18
                }
            }
        }
    }
});