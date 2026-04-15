document.addEventListener("DOMContentLoaded", async () => {
    const controlsContainer = document.getElementById("controls-container");
    const apiStatus = document.getElementById("api-status");
    const viewerCoords = document.getElementById("viewer-coords");
    const viewerLegend = document.getElementById("viewer-legend");

    let resizeTimer = null;
    let currentSegments = [];

    CanvasRenderer.initialize("simulator-canvas");

    try {
        const config = await ApiClient.getConfig();
        currentSegments = config.segments || [];
        apiStatus.textContent = "Conectado";
        buildLegend(currentSegments);
        buildControls(config.joints);
        await sendCurrentState();
    } catch (error) {
        console.error(error);
        apiStatus.textContent = "Error de conexión";
    }

    window.addEventListener("resize", () => {
        clearTimeout(resizeTimer);

        resizeTimer = setTimeout(async () => {
            try {
                CanvasRenderer.resizeToContainer();
                await sendCurrentState();
                apiStatus.textContent = "Conectado";
            } catch (error) {
                console.error(error);
                apiStatus.textContent = "Error al redimensionar";
            }
        }, 150);
    });

    function buildLegend(segments) {
        viewerLegend.innerHTML = "";

        segments.forEach((segment) => {
            const chip = document.createElement("div");
            chip.className = "legend-chip";
            chip.innerHTML = `
                <span class="legend-swatch" style="background:${segment.color};"></span>
                <span>${segment.label}</span>
            `;
            viewerLegend.appendChild(chip);
        });
    }

    function buildControls(joints) {
        controlsContainer.innerHTML = "";

        joints.forEach((joint) => {
            const meterWidth = calculateMeterWidth(joint.value, joint.min, joint.max);

            const card = document.createElement("div");
            card.className = "joint-card";
            card.style.setProperty("--joint-color", joint.color);

            card.innerHTML = `
                <div class="joint-header">
                    <div class="joint-title">${joint.label}</div>
                    <div class="joint-axis" style="background:${joint.color};">
                        ${joint.axis}
                    </div>
                </div>

                <div class="joint-value-row">
                    <div class="joint-value" id="value-${joint.key}">
                        ${Number(joint.value).toFixed(1)}°
                    </div>

                    <div class="joint-range-info">
                        <div>Rango</div>
                        <div>${joint.min}° a ${joint.max}°</div>
                    </div>
                </div>

                <div class="slider-row">
                    <div class="slider-bound">${joint.min}°</div>
                    <input
                        type="range"
                        id="slider-${joint.key}"
                        min="${joint.min}"
                        max="${joint.max}"
                        step="${joint.step}"
                        value="${joint.value}"
                        data-key="${joint.key}"
                        data-min="${joint.min}"
                        data-max="${joint.max}"
                    >
                    <div class="slider-bound">${joint.max}°</div>
                </div>

                <div class="joint-meter">
                    <div
                        class="joint-meter-fill"
                        id="meter-${joint.key}"
                        style="width:${meterWidth}%;"
                    ></div>
                </div>

                <div class="joint-footer">
                    <span>Control angular</span>
                    <span>Paso: ${joint.step}°</span>
                </div>
            `;

            controlsContainer.appendChild(card);
        });

        attachSliderEvents();
    }

    function attachSliderEvents() {
        const sliders = document.querySelectorAll('input[type="range"]');

        sliders.forEach((slider) => {
            slider.addEventListener("input", async () => {
                const key = slider.dataset.key;
                const value = Number(slider.value);
                const min = Number(slider.dataset.min);
                const max = Number(slider.dataset.max);

                document.getElementById(`value-${key}`).textContent = `${value.toFixed(1)}°`;
                updateMeter(key, value, min, max);

                try {
                    await sendCurrentState();
                    apiStatus.textContent = "Conectado";
                } catch (error) {
                    console.error(error);
                    apiStatus.textContent = "Error al simular";
                }
            });
        });
    }

    function calculateMeterWidth(value, min, max) {
        const range = max - min;

        if (range === 0) {
            return 0;
        }

        return ((value - min) / range) * 100;
    }

    function updateMeter(key, value, min, max) {
        const meter = document.getElementById(`meter-${key}`);

        if (!meter) {
            return;
        }

        meter.style.width = `${calculateMeterWidth(value, min, max)}%`;
    }

    function readState() {
        return {
            base: Number(document.getElementById("slider-base").value),
            shoulder: Number(document.getElementById("slider-shoulder").value),
            elbow: Number(document.getElementById("slider-elbow").value),
            wrist: Number(document.getElementById("slider-wrist").value)
        };
    }

    function buildSimulationPayload() {
        const state = readState();
        const viewerSize = CanvasRenderer.getViewerSize();

        return {
            ...state,
            viewer_width: viewerSize.width,
            viewer_height: viewerSize.height
        };
    }

    function updateViewerCoordinates(endEffector) {
        viewerCoords.textContent = `x: ${endEffector.x.toFixed(1)} | y: ${endEffector.y.toFixed(1)} | z: ${endEffector.z.toFixed(1)}`;
    }

    async function sendCurrentState() {
        CanvasRenderer.resizeToContainer();

        const payload = buildSimulationPayload();
        const response = await ApiClient.simulate(payload);

        if (response.segments && response.segments.length > 0) {
            currentSegments = response.segments;
            buildLegend(currentSegments);
        }

        CanvasRenderer.drawScene(response.scene);
        updateViewerCoordinates(response.end_effector);
    }
});