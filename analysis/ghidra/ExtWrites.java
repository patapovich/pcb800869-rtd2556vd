// Dump XDATA accesses (MOVX via DPTR) per function; DPTR/A resolved by backward scan within straight-line code.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import java.io.*;

public class ExtWrites extends GhidraScript {
    long imm(String s) { s = s.trim(); if (s.startsWith("#")) s = s.substring(1); return Long.decode(s); }
    @Override
    public void run() throws Exception {
        String outDir = getScriptArgs()[0];
        String name = currentProgram.getName().replace(".bin", "");
        PrintWriter pw = new PrintWriter(new FileWriter(outDir + "/" + name + ".tsv"));
        Listing listing = currentProgram.getListing();
        FunctionManager fm = currentProgram.getFunctionManager();
        ReferenceManager rm = currentProgram.getReferenceManager();
        InstructionIterator it = listing.getInstructions(true);
        while (it.hasNext() && !monitor.isCancelled()) {
            Instruction ins = it.next();
            String s = ins.toString();
            boolean wr = s.equals("MOVX @DPTR,A"), rd = s.equals("MOVX A,@DPTR");
            if (!wr && !rd) continue;
            long dptr = -1; int inc = 0; String val = ""; boolean valDone = !wr;
            Instruction p = ins.getPrevious();
            for (int k = 0; k < 12 && p != null; k++) {
                String ps = p.toString();
                if (!valDone) {
                    if (ps.startsWith("MOV A,#")) { val = String.format("%02X", imm(ps.substring(6)) & 0xff); valDone = true; }
                    else if (ps.equals("CLR A")) { val = "00"; valDone = true; }
                    else if (ps.startsWith("MOV A,") || ps.startsWith("ORL A") || ps.startsWith("ANL A") || ps.startsWith("MOVX A") || ps.startsWith("ADD") || ps.startsWith("INC A") || ps.startsWith("DEC A") || ps.startsWith("XRL A") || ps.startsWith("SWAP") || ps.startsWith("RL") || ps.startsWith("RR") || ps.startsWith("SUBB") || ps.startsWith("CPL A") || ps.startsWith("MOVC")) { val = "?"; valDone = true; }
                }
                if (ps.startsWith("MOV DPTR,#")) { dptr = imm(ps.substring(9)) + inc; break; }
                if (ps.equals("INC DPTR")) inc++;
                if (ps.contains("DPL") || ps.contains("DPH") || ps.startsWith("LCALL") || ps.startsWith("ACALL") || ps.startsWith("RET")) break;
                if (rm.getReferenceCountTo(p.getAddress()) > 0 && k > 0 && !ps.startsWith("MOV DPTR")) {
                    // p is a branch target; code before it may differ - still accept DPTR set at p itself only
                }
                Instruction pp = p.getPrevious();
                if (pp != null && pp.getFlowType().isJump() && !pp.getFlowType().isConditional()) break;
                p = pp;
            }
            Function f = fm.getFunctionContaining(ins.getAddress());
            String fe = f == null ? "-" : f.getEntryPoint().toString();
            pw.println(name + "\t" + fe + "\t" + ins.getAddress() + "\t" + (wr ? "W" : "R") + "\t" + (dptr < 0 ? "?" : String.format("%04X", dptr & 0xffff)) + "\t" + val);
        }
        pw.close();
        PrintWriter pf = new PrintWriter(new FileWriter(outDir + "/" + name + "_funcs.tsv"));
        for (Function f : fm.getFunctions(true)) {
            StringBuilder callers = new StringBuilder();
            for (Function c : f.getCallingFunctions(monitor)) callers.append(c.getEntryPoint()).append(",");
            pf.println(name + "\t" + f.getEntryPoint() + "\t" + f.getBody().getNumAddresses() + "\t" + callers);
        }
        pf.close();
        println("done " + name + " funcs=" + fm.getFunctionCount());
    }
}
