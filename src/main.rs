use std::{
    collections::HashMap,
    io::{self, BufRead, Write},
};
const N: usize = 6;

// Keys encode numeric values, not how many digits Excel displays.
fn key(xs: &[f64]) -> Option<[u64; N]> {
    if xs.len() != N {
        return None;
    }
    let mut k = [0; N];
    for (i, &x) in xs.iter().enumerate() {
        if !x.is_finite() || x.fract() == 0.0 || xs[..i].contains(&x) {
            return None;
        }
        k[i] = x.to_bits();
    }
    Some(k)
}
#[derive(Clone, Copy, Debug, PartialEq)]
enum Evidence {
    Link,
    External,
    Window,
    Scaled,
}
fn classify(e: Evidence, checked: bool) -> &'static str {
    match (e, checked) {
        (Evidence::Link, _) => "context",
        (Evidence::External, _) => "external_lead",
        (_, false) => "local_candidate",
        (_, true) => "reproduced_pattern",
    }
}
fn main() -> io::Result<()> {
    let mut seen = HashMap::new();
    let mut windows = 0;
    let mut out = io::BufWriter::new(io::stdout().lock());
    for line in io::stdin().lock().lines() {
        let s = line?;
        let fields: Vec<_> = s.split('\t').collect();
        if fields.first() == Some(&"classify") && fields.len() == 3 {
            let kind = match fields[1] {
                "link" => Evidence::Link,
                "external" => Evidence::External,
                "window" => Evidence::Window,
                "scaled" => Evidence::Scaled,
                _ => panic!("unknown evidence"),
            };
            let checked = fields[2].parse::<bool>().expect("expected true or false");
            writeln!(out, "{}", classify(kind, checked))?;
            continue;
        }
        assert!(fields.len() >= 3, "expected series, first row, values");
        let start: usize = fields[1].parse().expect("invalid first row");
        let values: Vec<f64> = fields[2..]
            .iter()
            .map(|v| v.parse().expect("invalid number"))
            .collect();
        for (offset, xs) in values.windows(N).enumerate() {
            if let Some(k) = key(xs) {
                windows += 1;
                let here = format!("{}:{}", fields[0], start + offset);
                if let Some(first) = seen.get(&k) {
                    writeln!(
                        out,
                        "{}\t{}\t{}",
                        classify(Evidence::Window, false),
                        first,
                        here
                    )?;
                } else {
                    seen.insert(k, here);
                }
            }
        }
    }
    writeln!(out, "summary\t{}\t{}", windows, seen.len())
}
#[test]
fn excludes_constants_and_integers() {
    assert!(key(&[1.1; 6]).is_none());
    assert!(key(&[1., 2., 3., 4., 5., 6.]).is_none());
    assert!(key(&[1.1, 2.1, 3.1, 4.1, 5.1, 6.1]).is_some());
}
#[test]
fn link_never_upgrades() {
    for b in [true, false] {
        assert_eq!(classify(Evidence::Link, b), "context");
    }
}
