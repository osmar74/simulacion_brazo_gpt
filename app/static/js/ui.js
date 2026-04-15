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
        buildControls(config.scene_controls || [], config.joints || []);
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

    function buildControls(sceneControls, joints) {
        controlsContainer.innerHTML = "";

        const allControls = [...sceneControls, ...joints];

        allControls.forEach((control) => {
            const meterWidth = calculateMeterWidth(control.value, control.min, control.max);

            const card = document.createElement("div");
            card.className = "joint-card";
            card.style.setProperty("--joint-color", control.color);

            card.innerHTML = `
                <div class="joint-header">
                    <div class="joint-title">${control.label}</div>
                    <div class="joint-axis" style="background:${control.color};">
                        ${control.axis}
                    </div>
                </div>

                <div class="joint-value-row">
                    <div class="joint-value" id="value-${control.key}">
                        ${Number(control.value).toFixed(1)}°
                    </div>

                    <div class="joint-range-info">
                        <div>Rango</div>
                        <div>${control.min}° a ${control.max}°</div>
                    </div>
                </div>

                <div class="slider-row">
                    <div class="slider-bound">${control.min}°</div>
                    <input
                        type="range"
                        id="slider-${control.key}"
                        min="${control.min}"
                        max="${control.max}"
                        step="${control.step}"
                        value="${control.value}"
                        data-key="${control.key}"
                        data-min="${control.min}"
                        data-max="${control.max}"
                    >
                    <div class="slider-bound">${control.max}°</div>
                </div>

                <div class="joint-meter">
                    <div
                        class="joint-meter-fill"
                        id="meter-${control.key}"
                        style="width:${meterWidth}%;"
                    ></div>
                </div>

                <div class="joint-footer">
                    <span>Control angular</span>
                    <span>Paso: ${control.step}°</span>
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
            wrist: Number(document.getElementById("slider-wrist").value),
            scene_yaw: Number(document.getElementById("slider-scene_yaw").value),
            scene_pitch: Number(document.getElementById("slider-scene_pitch").value)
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