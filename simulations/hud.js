/**
 * hud.js - Minimal HUD manager for simulations
 */
window.HUD = {
    init(num, title) {
        console.log(`HUD Initialized: ${num} - ${title}`);
        this.num = num;
        this.title = title;
    },
    draw(ctx, w, h) {
        // Handled by window.hudDraw in the simulation files
        if (window.hudDraw) window.hudDraw(ctx, w, h);
    }
};
