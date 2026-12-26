import jassimp.*; import java.util.*; import java.nio.*; import java.io.*;
/** Carga cada .X de A y su pareja de B con la libreria del juego y compara todo. java Check dll carpetaA carpetaB */
public class Check {
  static void mix(CRC c, Object o) { if (o instanceof FloatBuffer f) { f = f.duplicate(); f.rewind(); while (f.hasRemaining()) c.f(f.get()); } else if (o instanceof IntBuffer i) { i = i.duplicate(); i.rewind(); while (i.hasRemaining()) c.i(i.get()); } }
  static class CRC { long h = 1469598103934665603L; int n = 0; void i(int v) { h = (h ^ v) * 1099511628211L; n++; } void f(float v) { i(Float.floatToRawIntBits(v)); } void s(String v) { i(v == null ? 0 : v.hashCode()); } }
  static void node(CRC c, AiNode n) { c.s(n.getName()); Object t = n.getTransform(Jassimp.BUILTIN); AiMatrix4f m = (AiMatrix4f) t; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) c.f(m.get(i, j)); for (int k : n.getMeshes()) c.i(k); for (AiNode q : n.getChildren()) node(c, q); }
  static CRC scene(String p, boolean anim) throws Exception {
    Set<AiPostProcessSteps> st = anim ? EnumSet.of(AiPostProcessSteps.MAKE_LEFT_HANDED, AiPostProcessSteps.REMOVE_REDUNDANT_MATERIALS) : EnumSet.of(AiPostProcessSteps.FIND_INSTANCES, AiPostProcessSteps.MAKE_LEFT_HANDED, AiPostProcessSteps.LIMIT_BONE_WEIGHTS, AiPostProcessSteps.TRIANGULATE, AiPostProcessSteps.OPTIMIZE_MESHES, AiPostProcessSteps.REMOVE_REDUNDANT_MATERIALS, AiPostProcessSteps.JOIN_IDENTICAL_VERTICES);
    AiScene s = Jassimp.importFile(p, st); CRC c = new CRC(); if (s == null) return c;
    c.i(s.getNumMeshes()); for (AiMesh m : s.getMeshes()) { c.s(m.getName()); c.i(m.getNumVertices()); mix(c, m.getPositionBuffer()); mix(c, m.getNormalBuffer()); mix(c, m.getTexCoordBuffer(0)); mix(c, m.getFaceBuffer());
      for (AiBone b : m.getBones()) { c.s(b.getName()); AiMatrix4f x = (AiMatrix4f) b.getOffsetMatrix(Jassimp.BUILTIN); for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) c.f(x.get(i, j)); for (AiBoneWeight w : b.getBoneWeights()) { c.i(w.getVertexId()); c.f(w.getWeight()); } } }
    for (AiAnimation a : s.getAnimations()) { c.s(a.getName()); c.f((float) a.getDuration()); c.f((float) a.getTicksPerSecond()); for (AiNodeAnim n : a.getChannels()) { c.s(n.getNodeName()); c.i(n.getNumPosKeys()); c.i(n.getNumRotKeys()); c.i(n.getNumScaleKeys());
      for (int i = 0; i < n.getNumPosKeys(); i++) { c.f((float) n.getPosKeyTime(i)); c.f(n.getPosKeyX(i)); c.f(n.getPosKeyY(i)); c.f(n.getPosKeyZ(i)); } for (int i = 0; i < n.getNumRotKeys(); i++) { c.f((float) n.getRotKeyTime(i)); c.f(n.getRotKeyW(i)); c.f(n.getRotKeyX(i)); c.f(n.getRotKeyY(i)); c.f(n.getRotKeyZ(i)); } for (int i = 0; i < n.getNumScaleKeys(); i++) c.f(n.getScaleKeyX(i)); } }
    node(c, (AiNode) s.getSceneRoot(Jassimp.BUILTIN)); return c; }
  public static void main(String[] a) throws Exception {
    Jassimp.setLibraryLoader(new JassimpLibraryLoader() { public void loadLibrary() { System.load(a[0]); } });
    File A = new File(a[1]); ArrayList<File> L = new ArrayList<>(); ArrayDeque<File> q = new ArrayDeque<>(List.of(A)); while (!q.isEmpty()) for (File f : q.pop().listFiles()) if (f.isDirectory()) q.push(f); else if (f.getName().toLowerCase().endsWith(".x")) L.add(f);
    int bad = 0; long ta = 0, tb = 0, dat = 0; int part = a.length > 3 ? Integer.parseInt(a[3]) : 0, of = a.length > 4 ? Integer.parseInt(a[4]) : 1; int n = 0;
    for (int i = part; i < L.size(); i += of) { File f = L.get(i); String r = A.toPath().relativize(f.toPath()).toString(); boolean an = f.getPath().contains("anims_X"); n++;
      try { long t0 = System.nanoTime(); CRC x = scene(f.getPath(), an); long t1 = System.nanoTime(); CRC y = scene(new File(a[2], r).getPath(), an); long t2 = System.nanoTime(); ta += t1 - t0; tb += t2 - t1; dat += x.n; if (x.h != y.h || x.n != y.n || x.n < 50) { bad++; System.out.println("DISTINTO " + r + " " + x.n + " " + y.n); } }
      catch (Throwable e) { bad++; if (bad < 6) System.out.println("ERROR " + r + " " + e); } }
    System.out.printf("archivos %d  distintos %d  datos comparados %d  carga texto %d ms, comprimido %d ms%n", n, bad, dat, ta / 1000000, tb / 1000000); } }
