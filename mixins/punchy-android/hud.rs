// Android live-HUD drawing: runs on the finished HUD batch (the Starling
// base has no native_gui_render_post hook). `focused` is ignored by the
// editor renderer, so it is passed as true.
fn hud_punchy(
    game: &crate::game::Game<'_>,
    batch: horizon_client::hud::HudBatch,
) -> horizon_client::hud::HudBatch {
    let mut batch = batch;
    crate::game::punchy::render_gui(game, &mut batch, game.ui.hide_gui, true);
    batch
}
