set -eu
export RUSTFLAGS="-Ctarget-cpu=native"
(cd r7 && cargo build --release --locked --offline --bin native)
sed '/^\[lib\]/,/^\[dependencies\]/{ /^\[dependencies\]/!d; };s/name="native"/name="scale"/;s/path="native.rs"/path="scale.rs"/' r7/Cargo.toml >r8/Cargo.toml
cp r7/Cargo.lock r8/Cargo.lock
cargo build --release --offline --locked --manifest-path r8/Cargo.toml --bin scale --target-dir r7/target
cp r7/target/release/scale r8/scale
