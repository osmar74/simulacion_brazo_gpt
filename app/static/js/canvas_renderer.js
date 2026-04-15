window.CanvasRenderer = {
    canvas: null,
    ctx: null,
    originX: 0,
    originY: 0,
    scale: 28,

    initialize(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext("2d");
        this.originX = this.canvas.width / 2;
        this.originY = this.canvas.height / 2 + 40;
        this.drawBaseScene();
    },

    clear() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    },

    drawBaseScene() {
        this.clear();
        this.drawBackground();
        this.drawGrid();
        this.drawAxes();
        this.drawCenterBase();
        this.drawMessage();
    },

    drawBackground() {
        this.ctx.fillStyle = "#020915";
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
    },

    projectIso(x, y, z = 0) {
        const screenX = this.originX + (x - y) * this.scale;
        const screenY = this.originY + (x + y) * this.scale * 0.5 - z * this.scale;
        return { x: screenX, y: screenY };
    },

    drawLine3D(x1, y1, z1, x2, y2, z2, color, width = 1) {
        const ctx = this.ctx;
        const p1 = this.projectIso(x1, y1, z1);
        const p2 = this.projectIso(x2, y2, z2);

        ctx.strokeStyle = color;
        ctx.lineWidth = width;
        ctx.beginPath();
        ctx.moveTo(p1.x, p1.y);
        ctx.lineTo(p2.x, p2.y);
        ctx.stroke();
    },

    drawGrid() {
        const ctx = this.ctx;
        const gridMin = -10;
        const gridMax = 10;

        ctx.strokeStyle = "rgba(70, 110, 160, 0.22)";
        ctx.lineWidth = 1;

        for (let x = gridMin; x <= gridMax; x++) {
            this.drawLine3D(x, gridMin, 0, x, gridMax, 0, "rgba(70, 110, 160, 0.22)", 1);
        }

        for (let y = gridMin; y <= gridMax; y++) {
            this.drawLine3D(gridMin, y, 0, gridMax, y, 0, "rgba(70, 110, 160, 0.22)", 1);
        }

        this.drawFloorOutline(gridMin, gridMax);
    },

    drawFloorOutline(gridMin, gridMax) {
        const ctx = this.ctx;

        const p1 = this.projectIso(gridMin, gridMin, 0);
        const p2 = this.projectIso(gridMax, gridMin, 0);
        const p3 = this.projectIso(gridMax, gridMax, 0);
        const p4 = this.projectIso(gridMin, gridMax, 0);

        ctx.strokeStyle = "rgba(0, 217, 255, 0.18)";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(p1.x, p1.y);
        ctx.lineTo(p2.x, p2.y);
        ctx.lineTo(p3.x, p3.y);
        ctx.lineTo(p4.x, p4.y);
        ctx.closePath();
        ctx.stroke();
    },

    drawAxes() {
        this.drawArrow3D(0, 0, 0, 8, 0, 0, "#ff3b3b", "X");
        this.drawArrow3D(0, 0, 0, -8, 0, 0, "#ff3b3b", "-X");

        this.drawArrow3D(0, 0, 0, 0, 8, 0, "#00f7a5", "Y");
        this.drawArrow3D(0, 0, 0, 0, -8, 0, "#00f7a5", "-Y");

        this.drawArrow3D(0, 0, 0, 0, 0, 7, "#36a3ff", "Z");
        this.drawArrow3D(0, 0, 0, 0, 0, -4, "#36a3ff", "-Z");
    },

    drawArrow3D(x1, y1, z1, x2, y2, z2, color, label) {
        const ctx = this.ctx;
        const p1 = this.projectIso(x1, y1, z1);
        const p2 = this.projectIso(x2, y2, z2);

        ctx.strokeStyle = color;
        ctx.fillStyle = color;
        ctx.lineWidth = 2.5;

        ctx.beginPath();
        ctx.moveTo(p1.x, p1.y);
        ctx.lineTo(p2.x, p2.y);
        ctx.stroke();

        const angle = Math.atan2(p2.y - p1.y, p2.x - p1.x);
        const arrowSize = 10;

        ctx.beginPath();
        ctx.moveTo(p2.x, p2.y);
        ctx.lineTo(
            p2.x - arrowSize * Math.cos(angle - Math.PI / 6),
            p2.y - arrowSize * Math.sin(angle - Math.PI / 6)
        );
        ctx.lineTo(
            p2.x - arrowSize * Math.cos(angle + Math.PI / 6),
            p2.y - arrowSize * Math.sin(angle + Math.PI / 6)
        );
        ctx.closePath();
        ctx.fill();

        ctx.font = "bold 16px Arial";
        ctx.fillText(label, p2.x + 8, p2.y + 6);
    },

    drawCenterBase() {
        const ctx = this.ctx;
        const center = this.projectIso(0, 0, 0);

        ctx.strokeStyle = "#00f7a5";
        ctx.lineWidth = 2;

        ctx.beginPath();
        ctx.ellipse(center.x, center.y, 28, 14, 0, 0, Math.PI * 2);
        ctx.stroke();

        const top = this.projectIso(0, 0, 0.5);
        ctx.beginPath();
        ctx.moveTo(center.x, center.y);
        ctx.lineTo(top.x, top.y);
        ctx.stroke();

        ctx.fillStyle = "#00f7a5";
        ctx.beginPath();
        ctx.arc(center.x, center.y, 4, 0, Math.PI * 2);
        ctx.fill();
    },

    drawMessage() {
        const ctx = this.ctx;
        ctx.fillStyle = "#9fb9d9";
        ctx.font = "14px Arial";
        ctx.fillText(
            "Paso 2 corregido: malla isométrica plana lista. En el siguiente paso dibujaremos el brazo con puntos calculados en Python.",
            24,
            30
        );
    }
};