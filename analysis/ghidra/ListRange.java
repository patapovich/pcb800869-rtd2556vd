import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import java.io.*;
public class ListRange extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] a = getScriptArgs();
        AddressSpace code = currentProgram.getAddressFactory().getDefaultAddressSpace();
        long s = Long.parseLong(a[1], 16), e = Long.parseLong(a[2], 16);
        PrintWriter pw = new PrintWriter(new FileWriter(a[0]));
        Address p = code.getAddress(s);
        while (p.getOffset() < e) {
            Instruction ins = getInstructionAt(p);
            if (ins == null) { disassemble(p); ins = getInstructionAt(p); }
            if (ins == null) { pw.println(p + "  db " + String.format("%02x", getByte(p) & 0xff)); p = p.add(1); continue; }
            pw.println(p + "  " + ins);
            p = p.add(ins.getLength());
        }
        pw.close();
    }
}
