// Zeichnet die Zauberformen aus Shader/WirkungFormen.hlsl ohne Unity über Metal in ein Bild. Aufruf: swift Werkzeuge/formen.swift <Shaderdatei> <Ziel.png>
import Foundation
import Metal
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
let a = CommandLine.arguments, hlsl = try! String(contentsOfFile: a[1], encoding: .utf8).replacingOccurrences(of: "#ifndef WIRKUNG_FORMEN\n", with: "").replacingOccurrences(of: "\n#endif\n", with: "\n")
let g = 170, spalten = 18, zeilen = 12, b = g * spalten, h = g * zeilen
let src = """
#include <metal_stdlib>
using namespace metal;
#define frac fract
#define lerp mix
\(hlsl)
kernel void bild(texture2d<float, access::write> o [[texture(0)]], uint2 p [[thread_position_in_grid]]) {
  int G = \(g); int s = int(p.y) / G, sp = int(p.x) / G; float2 u = (float2(p % uint2(G)) + .5) / float(G) * 2.0 - 1.0; u.y = -u.y;
  float3 f[12] = { float3(1,.42,.12), float3(.45,.78,1), float3(.72,.58,.36), float3(.55,.6,1), float3(1,.85,.5), float3(.55,.28,.9), float3(.85,.7,.95), float3(.95,.16,.2), float3(.52,.92,.34), float3(.95,.34,.62), float3(.55,.80,.95), float3(.55,.85,.32) };
  float ls[3] = { .12, .4, .7 }; int art = sp < 3 ? 0 : sp < 6 ? 1 : sp < 9 ? 2 : sp < 11 ? 3 : sp < 13 ? 4 : sp < 16 ? 5 : 6; float l = art == 3 ? (sp == 9 ? .4 : .75) : art == 4 ? (sp == 11 ? .15 : .5) : art == 5 ? ls[sp - 13] : ls[sp % 3]; float z = 1.7 + float(sp) * .1, sa = float(s) * .37 + .2; float4 c = float4(0);
  float3 grund = float3(.20,.19,.18) * (.75 + .4 * Wolke(float2(p) * .03)) * (step(.03, abs(fract(float(p.x) / 85.0) - .5) ) * .15 + .85);
  if (art == 0) c = Boden(s, u, l, sa, f[s], z); else if (art == 1) c = Front(s, u, l, sa, f[s], z); else if (art == 2) c = Schlag(s, u, l, sa, f[s], z); else if (art == 3) c = Ansatz(s, u, l, sa, f[s], z); else if (art == 4) c = Saeule(s, float2(u.x, u.y * .5 + .5), l, sa, f[s], z); else if (art == 5) c = Schnitt(s, u, l * .8, sa, f[s], 2.6, z);
  else { float r = length(u); if (r < 1.0) { float3 n = float3(u, sqrt(1.0 - r * r)); c = Huelle(s, float2(atan2(n.x, n.z) / 3.14159, n.y), 1.0 - n.z, .4, sa, f[s], z); } }
  if (sp == 17) { float2 v = fract((u * .5 + .5) * 2.0) * 2.0 - 1.0; int form = s < 8 ? s : s - 8; float al = .25 + .2 * float(u.x > 0) + .25 * float(u.y > 0); int fs[8] = { 0, 1, 4, 2, 6, 7, 11, 9 }; c = Teil(form, v, al, .13 + .31 * float(u.x > 0) + .4 * float(u.y > 0), f[fs[form]]); }
  float3 q = grund * (1.0 - clamp(c.a, 0.0, 1.0)) + max(c.rgb, float3(0)); q = q / (1.0 + max(max(q.x, max(q.y, q.z)) - .8, 0.0)); o.write(float4(pow(clamp(q, 0.0, 1.0), float3(.75)), 1), p); }
"""
let d = MTLCreateSystemDefaultDevice()!; let lib: MTLLibrary
do { lib = try d.makeLibrary(source: src, options: nil) } catch { print(error); exit(1) }
let pipe = try! d.makeComputePipelineState(function: lib.makeFunction(name: "bild")!), td = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: .rgba8Unorm, width: b, height: h, mipmapped: false); td.usage = [.shaderWrite]; td.storageMode = .shared
let t = d.makeTexture(descriptor: td)!, cb = d.makeCommandQueue()!.makeCommandBuffer()!, e = cb.makeComputeCommandEncoder()!; e.setComputePipelineState(pipe); e.setTexture(t, index: 0); e.dispatchThreads(MTLSize(width: b, height: h, depth: 1), threadsPerThreadgroup: MTLSize(width: 16, height: 16, depth: 1)); e.endEncoding(); cb.commit(); cb.waitUntilCompleted()
var px = [UInt8](repeating: 0, count: b * h * 4); t.getBytes(&px, bytesPerRow: b * 4, from: MTLRegionMake2D(0, 0, b, h), mipmapLevel: 0)
let im = CGImage(width: b, height: h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: b * 4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.premultipliedLast.rawValue), provider: CGDataProvider(data: Data(px) as CFData)!, decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
let z = CGImageDestinationCreateWithURL(URL(fileURLWithPath: a[2]) as CFURL, UTType.png.identifier as CFString, 1, nil)!; CGImageDestinationAddImage(z, im, nil); CGImageDestinationFinalize(z); print("\(b)x\(h), \(Int((cb.gpuEndTime - cb.gpuStartTime) * 1e6)) µs")
