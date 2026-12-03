import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import java.io.*;
public class PrintFunc extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] a = getScriptArgs();
        PrintWriter pw = new PrintWriter(new FileWriter(a[0], true));
        AddressSpace code = currentProgram.getAddressFactory().getDefaultAddressSpace();
        for (int i = 1; i < a.length; i++) {
            Address ad = code.getAddress(Long.parseLong(a[i], 16));
            Function f = getFunctionContaining(ad);
            pw.println("==== " + currentProgram.getName() + " func " + (f == null ? "none" : f.getEntryPoint()) + " size " + (f == null ? 0 : f.getBody().getNumAddresses()));
            if (f == null) continue;
            StringBuilder cs = new StringBuilder();
            for (Function c : f.getCallingFunctions(monitor)) cs.append(c.getEntryPoint()).append(' ');
            pw.println("callers: " + cs);
            InstructionIterator it = currentProgram.getListing().getInstructions(f.getBody(), true);
            int n = 0;
            while (it.hasNext() && n++ < 400) { Instruction ins = it.next(); pw.println("  " + ins.getAddress() + "  " + ins); }
        }
        pw.close();
    }
}
