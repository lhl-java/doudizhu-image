// Compatibility entry for the current deterministic Node check. No browser/GUI.
// The old check expected costume actions to reuse the master still, predating
// the independently generated win/lose poses. Keep its old asset report intact.
console.log('Running current player lifecycle/source checks; historical player-validation.json is unchanged.');
await import('./check_player_lifecycle.mjs');
