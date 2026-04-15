document.addEventListener("DOMContentLoaded", async () => {
    const controlsContainer = document.getElementById("controls-container");
    const apiStatus = document.getElementById("api-status");
    const viewerCoords = document.getElementById("viewer-coords");

    let resizeTimer = null;

    CanvasRenderer.initialize("simulator-canvas");

    try {
        const config = await ApiClient.getConfig();
        apiStatus.textContent = "Conectado";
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

    function buildControls(joints) {
        controlsContainer.innerHTML = "";

        joints.forEach((joint) => {
            const card = document.createElement("div");
            card.className = "joint-card";

            card.innerHTML = `
                <div class="joint-header">
                    <div class="joint-title">${joint.label}</div>
                    <div class="joint-axis" style="background:${joint.color}; color:#04101a;">
                        ${joint.axis}
                    </div>
                </div>

                <div class="joint-value" id="value-${joint.key}">
                    ${Number(joint.value).toFixed(1)}°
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
                    >
                    <div class="slider-bound">${joint.max}°</div>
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

                document.getElementById(`value-${key}`).textContent = `${value.toFixed(1)}°`;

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

        CanvasRenderer.drawScene(response.scene);
        updateViewerCoordinates(response.end_effector);
    }
});