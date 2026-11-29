import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.file.*;
import java.sql.*;
import java.util.Locale;

public class Servidor {
    static final String DB = "jdbc:sqlite:evasao.db";

    public static void main(String[] args) throws Exception {
        HttpServer s = HttpServer.create(new InetSocketAddress(8080), 0);

        // Página do dashboard
        s.createContext("/", ex -> responder(ex, "text/html; charset=utf-8", Files.readString(Path.of("index.html"))));

        // Lista de alunos com risco (do mais crítico ao menos)
        s.createContext("/api/alunos", ex -> responder(ex, "application/json; charset=utf-8", consulta(
            "SELECT a.id, a.nome, a.curso, p.risco, p.nivel, p.motivo FROM alunos a " +
            "JOIN predicoes p ON p.aluno_id = a.id ORDER BY p.risco DESC", null,
            r -> String.format(Locale.US, "{\"id\":%d,\"nome\":\"%s\",\"curso\":\"%s\",\"risco\":%.2f,\"nivel\":\"%s\",\"motivo\":\"%s\"}",
                r.getInt(1), r.getString(2), r.getString(3), r.getDouble(4), r.getString(5), r.getString(6)))));

        // Histórico mês a mês de um aluno: /api/historico?id=7
        s.createContext("/api/historico", ex -> {
            String id = ex.getRequestURI().getQuery().replaceAll("\\D", "");
            responder(ex, "application/json; charset=utf-8", consulta(
                "SELECT mes, frequencia, nota FROM registros_mensais WHERE aluno_id = ? ORDER BY mes", id,
                r -> String.format(Locale.US, "{\"mes\":%d,\"frequencia\":%.1f,\"nota\":%.1f}", r.getInt(1), r.getDouble(2), r.getDouble(3))));
        });

        s.start();
        System.out.println("Dashboard em http://localhost:8080");
    }

    interface Linha { String montar(ResultSet r) throws SQLException; }

    // Executa o SQL e devolve uma lista JSON
    static String consulta(String sql, String parametro, Linha f) {
        StringBuilder json = new StringBuilder("[");
        try (Connection c = DriverManager.getConnection(DB); PreparedStatement p = c.prepareStatement(sql)) {
            if (parametro != null) p.setString(1, parametro);
            ResultSet r = p.executeQuery();
            while (r.next()) { if (json.length() > 1) json.append(","); json.append(f.montar(r)); }
        } catch (SQLException e) { e.printStackTrace(); }
        return json.append("]").toString();
    }

    static void responder(HttpExchange ex, String tipo, String corpo) throws java.io.IOException {
        byte[] b = corpo.getBytes("UTF-8");
        ex.getResponseHeaders().add("Content-Type", tipo);
        ex.sendResponseHeaders(200, b.length);
        ex.getResponseBody().write(b);
        ex.close();
    }
}