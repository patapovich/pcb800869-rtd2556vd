// Dump instructions touching 8051 port SFRs (P0-P3, bit or byte) per function.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import java.io.*;
import java.util.regex.*;
public class BitOps extends GhidraScript {
    @Override
    public void run() throws Exception {
        String outDir = getScriptArgs()[0];
        String name = currentProgram.getName().replace(".bin", "");
        PrintWriter pw = new PrintWriter(new FileWriter(outDir + "/" + name + "_bits.tsv"));
        Pattern bit = Pattern.compile("^(SETB|CLR|CPL|JB|JNB|JBC|MOV|ANL|ORL) .*\\b(0x8[0-7]|0x9[0-7]|0xa[0-7]|0xb[0-7]|P[0-3](\\.[0-7])?)\\b.*");
        Pattern byteop = Pattern.compile("^(MOV|ANL|ORL|XRL) (P[0-3]|0x80|0x90|0xa0|0xb0),.*");
        InstructionIterator it = currentProgram.getListing().getInstructions(true);
        while (it.hasNext()) {
            Instruction ins = it.next();
            String s = ins.toString();
            if (bit.matcher(s).matches() || byteop.matcher(s).matches()) {
                Function f = getFunctionContaining(ins.getAddress());
                pw.println(name + "\t" + (f == null ? "-" : f.getEntryPoint().toString()) + "\t" + ins.getAddress() + "\t" + s);
            }
        }
        pw.close();
    }
}
