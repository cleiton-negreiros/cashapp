function initCharts(summary, transactions) {
    const darkBg = '#0f172a';
    const textColor = '#94a3b8';
    const borderColor = '#1e293b';

    const catChart = echarts.init(document.getElementById('chart-categories'), null, { renderer: 'canvas' });
    const typeChart = echarts.init(document.getElementById('chart-types'), null, { renderer: 'canvas' });
    const monthlyChart = echarts.init(document.getElementById('chart-monthly'), null, { renderer: 'canvas' });

    const expenses = Object.entries(summary.categories)
        .filter(([k, v]) => v < 0)
        .map(([name, value]) => ({ name, value: Math.abs(value) }))
        .sort((a, b) => b.value - a.value);

    catChart.setOption({
        tooltip: {
            trigger: 'item',
            formatter: '{b}: R$ {c}',
            backgroundColor: '#1e293b',
            borderColor: '#334155',
            textStyle: { color: '#e2e8f0' }
        },
        series: [{
            type: 'pie',
            radius: ['40%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: { borderRadius: 6, borderColor: darkBg, borderWidth: 2 },
            label: { show: false },
            emphasis: {
                label: { show: true, fontSize: 12, fontWeight: 'bold', color: '#e2e8f0' }
            },
            data: expenses.map((item, i) => ({
                ...item,
                itemStyle: {
                    color: ['#ef4444', '#f97316', '#eab308', '#22c55e', '#06b6d4', '#3b82f6', '#8b5cf6', '#ec4899', '#64748b', '#a855f7'][i % 10]
                }
            }))
        }]
    });

    const typeData = Object.entries(summary.types).map(([name, value]) => ({
        name,
        value: Math.abs(value),
        itemStyle: { color: value >= 0 ? '#10b981' : '#ef4444' }
    }));

    typeChart.setOption({
        tooltip: {
            trigger: 'item',
            formatter: '{b}: R$ {c}',
            backgroundColor: '#1e293b',
            borderColor: '#334155',
            textStyle: { color: '#e2e8f0' }
        },
        series: [{
            type: 'pie',
            radius: '65%',
            itemStyle: { borderRadius: 6, borderColor: darkBg, borderWidth: 2 },
            label: {
                formatter: '{b}\nR$ {c}',
                color: textColor,
                fontSize: 11
            },
            data: typeData
        }]
    });

    const monthlyLabels = Object.keys(summary.monthly);
    const monthlyValues = Object.values(summary.monthly);
    const monthlyColors = monthlyValues.map(v => v >= 0 ? '#10b981' : '#ef4444');

    monthlyChart.setOption({
        tooltip: {
            trigger: 'axis',
            formatter: function(params) {
                const p = params[0];
                return `${p.name}<br/>R$ ${p.value.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}`;
            },
            backgroundColor: '#1e293b',
            borderColor: '#334155',
            textStyle: { color: '#e2e8f0' }
        },
        grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
        xAxis: {
            type: 'category',
            data: monthlyLabels,
            axisLine: { lineStyle: { color: borderColor } },
            axisLabel: { color: textColor, fontSize: 10, rotate: 30 }
        },
        yAxis: {
            type: 'value',
            axisLine: { show: false },
            splitLine: { lineStyle: { color: borderColor, type: 'dashed' } },
            axisLabel: {
                color: textColor,
                formatter: v => `R$ ${(v / 1000).toFixed(1)}k`
            }
        },
        series: [{
            data: monthlyValues,
            type: 'bar',
            itemStyle: {
                borderRadius: [4, 4, 0, 0],
                color: function(params) {
                    return params.value >= 0 ? '#10b981' : '#ef4444';
                }
            },
            barMaxWidth: 40
        }]
    });

    window.addEventListener('resize', () => {
        catChart.resize();
        typeChart.resize();
        monthlyChart.resize();
    });
}
