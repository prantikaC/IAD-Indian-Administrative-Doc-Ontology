import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.util.DLExpressivityChecker;
import java.io.File;
import java.util.Collections;
// Usage: java -cp HermiT.jar DLExpr.java file.owl  -> prints the DL expressivity (OWL API) and axiom counts
public class DLExpr {
  public static void main(String[] a) throws Exception {
    OWLOntologyManager m = OWLManager.createOWLOntologyManager();
    OWLOntology o = m.loadOntologyFromOntologyDocument(new File(a[0]));
    System.out.println("EXPRESSIVITY=" + new DLExpressivityChecker(Collections.singleton(o)).getDescriptionLogicName());
    System.out.println("LOGICAL_AXIOMS=" + o.getLogicalAxiomCount() + " AXIOMS=" + o.getAxiomCount());
  }
}
