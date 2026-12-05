{
  pkgs ? import <nixpkgs> { },
}:
pkgs.mkShell { buildInputs = [ pkgs.sox_ng ]; }
