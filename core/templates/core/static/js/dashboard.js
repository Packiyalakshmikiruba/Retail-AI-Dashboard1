const ctx = document.getElementById('salesChart');

new Chart(ctx, {

type:'bar',

data:{

labels:labels,

datasets:[{

label:'Product Sales',

data:values,

borderWidth:1

}]

},

options:{

responsive:true,

plugins:{

legend:{

display:true

}

}

}

});
const labels = JSON.parse(
    document.getElementById("chart-labels").textContent
);

const values = JSON.parse(
    document.getElementById("chart-values").textContent
);

const ctx = document.getElementById("salesChart");

new Chart(ctx, {
    type: "bar",
    data: {
        labels: labels,
        datasets: [{
            label: "Product Sales",
            data: values,
            backgroundColor: "#3498db"
        }]
    }
});
