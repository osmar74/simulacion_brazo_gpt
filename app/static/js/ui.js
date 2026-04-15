document.addEventListener("DOMContentLoaded", async () => {
    const controlsContainer = document.getElementById("controls-container");
    const apiStatus = document.getElementById("api-status");
    const viewerCoords = document.getElementById("viewer-coords");
    const viewerLegend = document.getElementById("viewer-legend");

    const diagAngles = document.getElementById("diag-angles");
    const diagScene = document.getElementById("diag-scene");
    const diagEndEffector = document.getElementById("diag-end-effector");
    const diagViewer = document.getElementById("diag-viewer");
    const diagJoints = document.getElementById("diag-joints");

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
            const valueSuffix = control.key === "scene_scale" ? "" : "°";
            const rangeSuffix = control.key === "scene_scale" ? "" : "°";
            const footerLabel = control.key === "scene_scale" ? "Escala visual" : "Control angular";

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
                        ${Number(control.value).toFixed(1)}${valueSuffix}
                    </div>

                    <div class="joint-range-info">
                        <div>Rango</div>
                        <div>${control.min}${rangeSuffix} a ${control.max}${rangeSuffix}</div>
                    </div>
                </div>

                <div class="slider-row">
                    <div class="slider-bound">${control.min}${rangeSuffix}</div>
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
                    <div class="slider-bound">${control.max}${rangeSuffix}</div>
                </div>

                <div class="joint-meter">
                    <div
                        class="joint-meter-fill"
                        id="meter-${control.key}"
                        style="width:${meterWidth}%;"
                    ></div>
                </div>

                <div class="joint-footer">
                    <span>${footerLabel}</span>
                    <span>Paso: ${control.step}</span>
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
                const valueSuffix = key === "scene_scale" ? "" : "°";

                document.getElementById(`value-${key}`).textContent = `${value.toFixed(1)}${valueSuffix}`;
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
            scene_pitch: Number(document.getElementById("slider-scene_pitch").value),
            scene_scale: Number(document.getElementById("slider-scene_scale").value)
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

    function createDiagLines(dataMap) {
        return Object.entries(dataMap)
            .map(([key, value]) => `
                <div class="diag-line">
                    <span class="diag-key">${key}</span>
                    <span class="diag-value">${value}</span>
                </div>
            `)
            .join("");
    }

    function renderDiagnostics(response) {
        const diagnostics = response.diagnostics || {};
        const endEffector = response.end_effector || { x: 0, y: 0, z: 0 };

        diagAngles.innerHTML = createDiagLines({
            Base: `${(diagnostics.angles?.base ?? 0).toFixed(1)}°`,
            Hombro: `${(diagnostics.angles?.shoulder ?? 0).toFixed(1)}°`,
            Codo: `${(diagnostics.angles?.elbow ?? 0).toFixed(1)}°`,
            Muñeca: `${(diagnostics.angles?.wrist ?? 0).toFixed(1)}°`
        });

        diagScene.innerHTML = createDiagLines({
            Giro: `${(diagnostics.scene_rotation?.yaw ?? 0).toFixed(1)}°`,
            Inclinación: `${(diagnostics.scene_rotation?.pitch ?? 0).toFixed(1)}°`
        });

        diagEndEffector.innerHTML = createDiagLines({
            X: (endEffector.x ?? 0).toFixed(2),
            Y: (endEffector.y ?? 0).toFixed(2),
            Z: (endEffector.z ?? 0).toFixed(2)
        });

        diagViewer.innerHTML = createDiagLines({
            Width: `${diagnostics.viewer?.width ?? 0}px`,
            Height: `${diagnostics.viewer?.height ?? 0}px`,
            Escala: `${(diagnostics.viewer?.scale ?? 0).toFixed(1)}`
        });

        renderJointTable(diagnostics.joints_world || {});
    }

    function renderJointTable(jointsWorld) {
        diagJoints.innerHTML = `
            <div class="diag-row diag-row-header">
                <div>Nodo</div>
                <div>X</div>
                <div>Y</div>
                <div>Z</div>
            </div>
        `;

        Object.entries(jointsWorld).forEach(([key, value]) => {
            const row = document.createElement("div");
            row.className = "diag-row";
            row.innerHTML = `
                <div>${key}</div>
                <div>${Number(value.x).toFixed(2)}</div>
                <div>${Number(value.y).toFixed(2)}</div>
                <div>${Number(value.z).toFixed(2)}</div>
            `;
            diagJoints.appendChild(row);
        });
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
        renderDiagnostics(response);
    }
});