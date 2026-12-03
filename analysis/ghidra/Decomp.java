import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import java.io.*;
public class Decomp extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] a = getScriptArgs();
        PrintWriter pw = new PrintWriter(new FileWriter(a[0], true));
        DecompInterface di = new DecompInterface();
        di.openProgram(currentProgram);
        AddressSpace code = currentProgram.getAddressFactory().getDefaultAddressSpace();
        for (int i = 1; i < a.length; i++) {
            Address ad = code.getAddress(Long.parseLong(a[i], 16));
            Function f = getFunctionContaining(ad);
            if (f == null) { disassemble(ad); f = createFunction(ad, null); }
            if (f == null) { pw.println("// no func at " + a[i]); continue; }
            StringBuilder cs = new StringBuilder();
            for (Function c : f.getCallingFunctions(monitor)) cs.append(c.getEntryPoint()).append(' ');
            pw.println("// ===== " + currentProgram.getName() + " " + f.getEntryPoint() + " callers: " + cs);
            DecompileResults r = di.decompileFunction(f, 60, monitor);
            pw.println(r.decompileCompleted() ? r.getDecompiledFunction().getC() : "// decompile failed: " + r.getErrorMessage());
        }
        pw.close();
    }
}
