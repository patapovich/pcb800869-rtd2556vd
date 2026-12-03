// Apply names from names_ours.tsv to functions in this bank program (bank rows + common rows).
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import java.nio.file.*;
import java.util.*;
public class ApplyNames extends GhidraScript {
    @Override
    public void run() throws Exception {
        String tsv = getScriptArgs()[0];
        String name = currentProgram.getName().replace(".bin", "");
        String bank = name.substring(name.indexOf("_b") + 2);
        AddressSpace code = currentProgram.getAddressFactory().getDefaultAddressSpace();
        int n = 0;
        for (String l : Files.readAllLines(Paths.get(tsv))) {
            String[] p = l.split("\t");
            if (p[0].equals("our_bank")) continue;
            if (!(p[0].equals(bank) || p[0].equals("C"))) continue;
            Address a = code.getAddress(Long.parseLong(p[1], 16));
            String nm = p[2].replaceFirst("^_", "") + (p[5].equals("exact") ? "" : "_m");  // _m = fuzzy/ngram
            Function f = getFunctionAt(a);
            if (f == null) { disassemble(a); f = createFunction(a, nm); }
            if (f != null) { f.setName(nm, SourceType.IMPORTED); n++; }
        }
        println("named " + n + " in " + name);
    }
}
