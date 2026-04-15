window.CanvasRenderer = {
    canvas: null,
    ctx: null,
    lastScene: null,

    initialize(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext("2d");
        this.resizeToContainer();
        this.drawEmptyScene();
    },

    resizeToContainer() {
        if (!this.canvas) {
            return;
        }

        const rect = this.canvas.getBoundingClientRect();
        const width = Math.max(800, Math.floor(rect.width));
        const height = Math.max(500, Math.floor(rect.height));

        const changed = this.canvas.width !== width || this.canvas.height !== height;

        if (changed) {
            this.canvas.width = width;
            this.canvas.height = height;

            if (this.lastScene) {
                this.drawScene(this.lastScene);
            } else {
                this.drawEmptyScene();
            }
        }
    },

    getViewerSize() {
        return {
            width: this.canvas ? this.canvas.width : 1200,
            height: this.canvas ? this.canvas.height : 700
        };
    },

    clear() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    },

    drawBackground() {
        this.ctx.fillStyle = "#020915";
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
    },

    drawEmptyScene() {
        this.clear();
        this.drawBackground();

        this.ctx.fillStyle = "#9fb9d9";
        this.ctx.font = "14px Arial";
        this.ctx.fillText(
            "Esperando datos calculados por el backend...",
            24,
            30
        );
    },

    drawScene(scene) {
        if (!scene) {
            this.drawEmptyScene();
            return;
        }

        this.lastScene = scene;

        this.clear();
        this.drawBackground();

        this.drawLineCollection(scene.grid_lines);
        this.drawPolyline(scene.floor_outline);

        if (scene.pedestal) {
            this.drawPolyline(scene.pedestal.bottom);
            this.drawLineCollection(scene.pedestal.edges);
            this.drawPolyline(scene.pedestal.top);
        }

        this.drawAxisCollection(scene.axes);

        if (scene.base_shape) {
            this.drawPolyline(scene.base_shape.ring);
            this.drawLine(scene.base_shape.center_line);
            this.drawSimplePoint(scene.base_shape.center_point);
        }

        this.drawLineCollection(scene.base_marker_lines);
        this.drawLineCollection(scene.shadow_lines);
        this.drawLineCollection(scene.arm_lines);
        this.drawPolylineCollection(scene.joint_rings);
        this.drawLineCollection(scene.tool_lines);
        this.drawJointPoints(scene.joint_points);
    },

    drawLineCollection(lines) {
        if (!lines) {
            return;
        }

        lines.forEach((line) => this.drawLine(line));
    },

    drawPolylineCollection(polylines) {
        if (!polylines) {
            return;
        }

        polylines.forEach((polyline) => this.drawPolyline(polyline));
    },

    drawAxisCollection(axes) {
        if (!axes) {
            return;
        }

        axes.forEach((axis) => {
            this.drawLine(axis);

            if (axis.label) {
                this.drawLabel(axis.label);
            }
        });
    },

    drawLine(line) {
        if (!line) {
            return;
        }

        const ctx = this.ctx;

        ctx.strokeStyle = line.color || "#ffffff";
        ctx.lineWidth = line.width || 1;
        ctx.lineCap = "round";
        ctx.lineJoin = "round";

        ctx.beginPath();
        ctx.moveTo(line.start.x, line.start.y);
        ctx.lineTo(line.end.x, line.end.y);
        ctx.stroke();
    },

    drawPolyline(polyline) {
        if (!polyline || !polyline.points || polyline.points.length === 0) {
            return;
        }

        const ctx = this.ctx;
        const points = polyline.points;

        ctx.strokeStyle = polyline.color || "#ffffff";
        ctx.lineWidth = polyline.width || 1;
        ctx.lineCap = "round";
        ctx.lineJoin = "round";

        ctx.beginPath();
        ctx.moveTo(points[0].x, points[0].y);

        for (let index = 1; index < points.length; index += 1) {
            ctx.lineTo(points[index].x, points[index].y);
        }

        if (polyline.closed) {
            ctx.closePath();
        }

        ctx.stroke();
    },

    drawSimplePoint(point) {
        if (!point || !point.position) {
            return;
        }

        const ctx = this.ctx;

        ctx.fillStyle = point.color || "#ffffff";
        ctx.beginPath();
        ctx.arc(
            point.position.x,
            point.position.y,
            point.radius || 4,
            0,
            Math.PI * 2
        );
        ctx.fill();
    },

    drawJointPoints(points) {
        if (!points) {
            return;
        }

        points.forEach((point) => {
            this.drawSimplePoint(point);

            if (point.label) {
                this.drawLabel({
                    text: point.label,
                    x: point.position.x + 10,
                    y: point.position.y - 10,
                    color: point.color || "#ffffff"
                });
            }
        });
    },

    drawLabel(label) {
        if (!label) {
            return;
        }

        const ctx = this.ctx;

        ctx.fillStyle = label.color || "#ffffff";
        ctx.font = "bold 15px Arial";
        ctx.fillText(label.text, label.x, label.y);
    }
};