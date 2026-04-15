window.ApiClient = {
    async getConfig() {
        const response = await fetch("/api/config");

        if (!response.ok) {
            throw new Error("No se pudo cargar la configuración del simulador.");
        }

        return await response.json();
    },

    async simulate(payload) {
        const response = await fetch("/api/simulate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            throw new Error("No se pudo enviar el estado del simulador.");
        }

        return await response.json();
    }
};