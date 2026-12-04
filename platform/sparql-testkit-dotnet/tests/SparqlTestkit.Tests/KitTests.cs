// SPDX-License-Identifier: MPL-2.0
using System.Text;
using System.Text.Json;
using Lattice.SparqlTestkit;
using Xunit;

namespace Lattice.SparqlTestkit.Tests;

public class KitTests
{
    private static string Q(string text) => "{\"op\": \"query\", \"text\": " + Kit.JsonString(text) + "}";

    private static string U(string text) => "{\"op\": \"update\", \"text\": " + Kit.JsonString(text) + "}";

    private static string Load(string format, string data) => "{\"op\": \"load\", \"format\": \"" + format + "\", \"data\": " + Kit.JsonString(data) + "}";

    private static JsonElement Parsed(string answer) => JsonDocument.Parse(answer).RootElement;

    private static bool IsError(string answer) => answer.StartsWith("{\"error\":");

    private static bool IsTrue(string answer) => Parsed(answer).GetProperty("result").GetProperty("boolean").GetBoolean();

    private static JsonElement Bindings(string answer) => Parsed(answer).GetProperty("result").GetProperty("results").GetProperty("bindings");

    private const string Ok = "{\"result\": \"ok\"}";

    [Fact]
    public void LoadThenSelectGivesSparqlJsonWithDatatypesAndLanguageTags()
    {
        var kit = new Kit();
        Assert.Equal(Ok, kit.Answer(Load("nquads", "<urn:s> <urn:p> \"1\"^^<http://www.w3.org/2001/XMLSchema#integer> <urn:g> .\n<urn:s> <urn:q> \"hi\"@en .\n<urn:s> <urn:r> \"plain\" .\n")));
        var answer = Parsed(kit.Answer(Q("SELECT ?o WHERE { GRAPH <urn:g> { <urn:s> <urn:p> ?o } }")));
        Assert.Equal("select", answer.GetProperty("form").GetString());
        var term = Bindings(kit.Answer(Q("SELECT ?o WHERE { GRAPH <urn:g> { <urn:s> <urn:p> ?o } }")))[0].GetProperty("o");
        Assert.Equal("1", term.GetProperty("value").GetString());
        Assert.Equal("http://www.w3.org/2001/XMLSchema#integer", term.GetProperty("datatype").GetString());
        Assert.Equal("en", Bindings(kit.Answer(Q("SELECT ?o WHERE { <urn:s> <urn:q> ?o }")))[0].GetProperty("o").GetProperty("xml:lang").GetString());
        var plain = Bindings(kit.Answer(Q("SELECT ?o WHERE { <urn:s> <urn:r> ?o }")))[0].GetProperty("o");
        Assert.Equal("literal", plain.GetProperty("type").GetString());
        Assert.False(plain.TryGetProperty("datatype", out _));
    }

    [Fact]
    public void HeadVarsFollowTheSelectClauseAndAnUnboundVariableIsLeftOut()
    {
        var kit = new Kit();
        kit.Answer(U("INSERT DATA { <urn:s> <urn:p> 1 }"));
        var answer = Parsed(kit.Answer(Q("SELECT ?z ?a ?o WHERE { <urn:s> <urn:p> ?o OPTIONAL { <urn:s> <urn:none> ?a } OPTIONAL { <urn:s> <urn:none> ?z } }")));
        var vars = answer.GetProperty("result").GetProperty("head").GetProperty("vars").EnumerateArray().Select(v => v.GetString()).ToArray();
        Assert.Equal(new[] { "z", "a", "o" }, vars);
        var binding = answer.GetProperty("result").GetProperty("results").GetProperty("bindings")[0];
        Assert.False(binding.TryGetProperty("a", out _));
        Assert.True(binding.TryGetProperty("o", out _));
    }

    [Fact]
    public void AskAndConstructAndAnErrorThatDoesNotEndTheServer()
    {
        var kit = new Kit();
        kit.Answer(U("INSERT DATA { <urn:s> <urn:p> 1 }"));
        Assert.True(IsTrue(kit.Answer(Q("ASK { <urn:s> <urn:p> 1 }"))));
        var graph = Parsed(kit.Answer(Q("CONSTRUCT { ?s <urn:r> ?o } WHERE { ?s <urn:p> ?o }")));
        Assert.Equal("graph", graph.GetProperty("form").GetString());
        Assert.Contains("<urn:r>", graph.GetProperty("result").GetString());
        var described = Parsed(kit.Answer(Q("DESCRIBE <urn:s>")));
        Assert.Equal("graph", described.GetProperty("form").GetString());
        Assert.True(IsError(kit.Answer(Q("SELECT WHERE {"))));
        Assert.True(IsError(kit.Answer("not json")));
        Assert.True(IsError(kit.Answer("{\"op\": \"nope\"}")));
        Assert.True(IsError(kit.Answer("{\"text\": \"x\"}")));
        Assert.True(IsError(kit.Answer("{\"op\": \"query\"}")));
        Assert.True(IsTrue(kit.Answer(Q("ASK { <urn:s> <urn:p> 1 }"))));
    }

    [Fact]
    public void AFailingLoadLeavesTheDatasetAsItWas()
    {
        var kit = new Kit();
        kit.Answer(U("INSERT DATA { <urn:s> <urn:p> 1 }"));
        Assert.True(IsError(kit.Answer("{\"op\": \"load\", \"format\": \"nquads\", \"data\": \"<urn:a> <urn:p> 2 .\\n<urn:broken\"}")));
        Assert.False(IsTrue(kit.Answer(Q("ASK { <urn:a> <urn:p> 2 }"))));
        Assert.True(IsTrue(kit.Answer(Q("ASK { <urn:s> <urn:p> 1 }"))));
        Assert.True(IsError(kit.Answer(Load("turtle", ""))));
    }

    [Fact]
    public void AFailingUpdateLeavesTheDatasetAsItWas()
    {
        var kit = new Kit();
        kit.Answer(U("INSERT DATA { <urn:s> <urn:p> 1 }"));
        // The first operation succeeds, the second names a SERVICE that cannot be reached, so it fails while running
        var answer = kit.Answer(U("INSERT DATA { <urn:a> <urn:p> 1 } ; INSERT { <urn:b> <urn:p> 2 } WHERE { SERVICE <http://localhost:1/sparql> { ?s ?p ?o } }"));
        Assert.True(IsError(answer), answer);
        Assert.False(IsTrue(kit.Answer(Q("ASK { <urn:a> <urn:p> 1 }"))));
        Assert.True(IsTrue(kit.Answer(Q("ASK { <urn:s> <urn:p> 1 }"))));
        Assert.True(IsError(kit.Answer(U("INSERT DATA {"))));
    }

    [Fact]
    public void AnUpdateThatSucceedsIsKeptAcrossTheCopyItRunsOn()
    {
        var kit = new Kit();
        Assert.Equal(Ok, kit.Answer(U("CREATE GRAPH <urn:empty> ; INSERT DATA { GRAPH <urn:g> { <urn:s> <urn:p> 1 } }")));
        Assert.Equal(Ok, kit.Answer(U("INSERT DATA { <urn:x> <urn:p> 2 }")));
        Assert.True(IsTrue(kit.Answer(Q("ASK { GRAPH <urn:g> { <urn:s> <urn:p> 1 } }"))));
        Assert.True(IsTrue(kit.Answer(Q("ASK { <urn:x> <urn:p> 2 }"))));
        kit.Answer(Load("nquads", "_:b <urn:p> \"1\" .\n"));
        kit.Answer(U("INSERT DATA { <urn:y> <urn:p> 3 }"));
        kit.Answer(Load("nquads", "_:b <urn:q> \"2\" .\n"));
        Assert.True(IsTrue(kit.Answer(Q("ASK { ?b <urn:p> \"1\" . ?b <urn:q> \"2\" }"))));
    }

    [Fact]
    public void ResetEmptiesEveryGraph()
    {
        var kit = new Kit();
        kit.Answer(U("INSERT DATA { <urn:s> <urn:p> 1 . GRAPH <urn:g> { <urn:s> <urn:p> 2 } }"));
        Assert.Equal(Ok, kit.Answer("{\"op\": \"reset\"}"));
        Assert.False(IsTrue(kit.Answer(Q("ASK { { ?s ?p ?o } UNION { GRAPH ?g { ?s ?p ?o } } }"))));
    }

    [Fact]
    public void TheDefaultGraphIsNotTheUnionOfTheNamedGraphs()
    {
        var kit = new Kit();
        kit.Answer(Load("nquads", "<urn:s> <urn:p> \"named\" <urn:g> .\n"));
        Assert.False(IsTrue(kit.Answer(Q("ASK { ?s ?p ?o }"))));
        Assert.True(IsTrue(kit.Answer(Q("ASK { GRAPH ?g { ?s ?p ?o } }"))));
        kit.Answer(Load("nquads", "<urn:s> <urn:p> \"dflt\" .\n"));
        Assert.Single(Bindings(kit.Answer(Q("SELECT ?o WHERE { ?s ?p ?o }"))).EnumerateArray());
    }

    [Fact]
    public void ServeAnswersOneLinePerRequestAndSkipsBlankLines()
    {
        var output = new StringWriter();
        new Kit().Serve(new StringReader("{\"op\": \"reset\"}\n\n{\"op\": \"x\"}\n"), output);
        var lines = output.ToString().Split('\n', StringSplitOptions.RemoveEmptyEntries);
        Assert.Equal(2, lines.Length);
        Assert.Equal(Ok, lines[0]);
        Assert.True(IsError(lines[1]));
        Assert.DoesNotContain('\r', output.ToString());
    }

    [Fact]
    public void DatasetsAreSeparateAndAReusedBlankNodeLabelIsTheSameNode()
    {
        var kit = new Kit();
        kit.Answer("{\"op\": \"update\", \"dataset\": \"a\", \"text\": \"INSERT DATA { <urn:s> <urn:p> 1 }\"}");
        Assert.False(IsTrue(kit.Answer("{\"op\": \"query\", \"dataset\": \"b\", \"text\": \"ASK { <urn:s> <urn:p> 1 }\"}")));
        kit.Answer(Load("nquads", "_:x <urn:p> \"1\" .\n"));
        kit.Answer(Load("nquads", "_:x <urn:q> \"2\" .\n"));
        Assert.True(IsTrue(kit.Answer(Q("ASK { ?b <urn:p> \"1\" . ?b <urn:q> \"2\" }"))));
        kit.Answer(Load("trig", "@prefix : <urn:> . _:x :r 3 . GRAPH :h { _:x :r 4 }"));
        Assert.True(IsTrue(kit.Answer(Q("ASK { ?b <urn:p> \"1\" . ?b <urn:r> 3 }"))));
        kit.Answer("{\"op\": \"drop\", \"dataset\": \"a\"}");
        Assert.False(IsTrue(kit.Answer("{\"op\": \"query\", \"dataset\": \"a\", \"text\": \"ASK { <urn:s> <urn:p> 1 }\"}")));
    }

    [Fact]
    public void AnIriIsReportedAsWritten()
    {
        var kit = new Kit();
        kit.Answer(Load("nquads", "<http://example.org> <http://example.org/p> <http://example.org/A%20b> .\n"));
        var row = Bindings(kit.Answer(Q("SELECT ?s ?o WHERE { ?s ?p ?o }")))[0];
        Assert.Equal("http://example.org", row.GetProperty("s").GetProperty("value").GetString());
        Assert.Equal("http://example.org/A%20b", row.GetProperty("o").GetProperty("value").GetString());
    }

    [Fact]
    public void TextOutsideTheBasicPlaneAndControlCharactersSurviveTheRoundTrip()
    {
        var kit = new Kit();
        var value = "quote \" backslash \\ newline \n tab \t \u00e9 \u2603 \U0001F600";
        kit.Answer(U("INSERT DATA { <urn:s> <urn:p> " + EscapedLiteral(value) + " }"));
        Assert.Equal(value, Bindings(kit.Answer(Q("SELECT ?o WHERE { <urn:s> <urn:p> ?o }")))[0].GetProperty("o").GetProperty("value").GetString());
        var graph = Parsed(kit.Answer(Q("CONSTRUCT { ?s ?p ?o } WHERE { ?s ?p ?o }"))).GetProperty("result").GetString()!;
        Assert.Contains("\\n", graph);
        Assert.EndsWith(" .\n", graph);
    }

    [Fact]
    public void AConstructedPlainLiteralIsWrittenWithoutADatatype()
    {
        var kit = new Kit();
        kit.Answer(U("INSERT DATA { <urn:s> <urn:p> \"plain\" , \"tagged\"@en , 7 }"));
        var graph = Parsed(kit.Answer(Q("CONSTRUCT { ?s ?p ?o } WHERE { ?s ?p ?o }"))).GetProperty("result").GetString()!;
        Assert.Contains("<urn:s> <urn:p> \"plain\" .\n", graph);
        Assert.Contains("<urn:s> <urn:p> \"tagged\"@en .\n", graph);
        Assert.Contains("<urn:s> <urn:p> \"7\"^^<http://www.w3.org/2001/XMLSchema#integer> .\n", graph);
    }

    private static string EscapedLiteral(string value) => "\"" + value.Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", "\\n").Replace("\t", "\\t") + "\"";
}
