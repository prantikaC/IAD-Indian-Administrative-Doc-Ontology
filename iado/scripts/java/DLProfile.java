import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.*;
import java.io.File;
// Usage: java -cp HermiT.jar DLProfile.java file.owl  -> prints OWL 2 DL profile violations
public class DLProfile {
  public static void main(String[] a) throws Exception {
    OWLOntologyManager m = OWLManager.createOWLOntologyManager();
    OWLOntology o = m.loadOntologyFromOntologyDocument(new File(a[0]));
    OWLProfileReport r = new OWL2DLProfile().checkOntology(o);
    System.out.println("IN_OWL2_DL=" + r.isInProfile() + " violations=" + r.getViolations().size());
    for (OWLProfileViolation v : r.getViolations()) { System.out.println("  " + v.toString().replaceAll("\\s+", " ")); }  // one line each
  }
}
