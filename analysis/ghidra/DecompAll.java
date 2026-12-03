import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import java.io.*;
public class DecompAll extends GhidraScript {
    @Override
    public void run() throws Exception {
        String outDir = getScriptArgs()[0];
        long commonEnd = Long.decode(getScriptArgs()[1]);
        String name = currentProgram.getName().replace(".bin", "");
        boolean bank0 = name.endsWith("_b0");
        PrintWriter pw = new PrintWriter(new FileWriter(outDir + "/" + name + ".c"));
        DecompInterface di = new DecompInterface();
        di.openProgram(currentProgram);
        int n = 0;
        for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
            if (!bank0 && f.getEntryPoint().getOffset() < commonEnd) continue;
            StringBuilder cs = new StringBuilder();
            for (Function c : f.getCallingFunctions(monitor)) cs.append(c.getEntryPoint().getOffset() < commonEnd ? "C:" : "").append(String.format("%04x ", c.getEntryPoint().getOffset()));
            pw.println("// @@ " + name + " " + String.format("%04x", f.getEntryPoint().getOffset()) + " callers: " + cs);
            DecompileResults r = di.decompileFunction(f, 30, monitor);
            pw.println(r.decompileCompleted() ? r.getDecompiledFunction().getC() : "// decompile failed");
            n++;
        }
        pw.close();
        println("decompiled " + n + " in " + name);
    }
}
