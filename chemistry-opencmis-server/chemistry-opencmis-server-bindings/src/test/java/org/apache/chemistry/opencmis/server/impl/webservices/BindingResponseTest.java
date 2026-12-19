/*
 * Licensed to the Apache Software Foundation (ASF) under one
 * or more contributor license agreements.  See the NOTICE file
 * distributed with this work for additional information
 * regarding copyright ownership.  The ASF licenses this file
 * to you under the Apache License, Version 2.0 (the
 * "License"); you may not use this file except in compliance
 * with the License.  You may obtain a copy of the License at
 *
 * http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing,
 * software distributed under the License is distributed on an
 * "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
 * KIND, either express or implied.  See the License for the
 * specific language governing permissions and limitations
 * under the License.
 */
package org.apache.chemistry.opencmis.server.impl.webservices;

import static org.junit.Assert.*;

import java.io.InputStream;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.lang.reflect.Proxy;
import java.util.concurrent.atomic.AtomicReference;

import jakarta.servlet.http.Cookie;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import org.apache.chemistry.opencmis.commons.impl.UrlBuilder;
import org.apache.chemistry.opencmis.server.impl.atompub.CmisAtomPubServlet;
import org.apache.chemistry.opencmis.server.impl.browser.ObjectService;
import org.apache.chemistry.opencmis.server.shared.ThresholdOutputStream;
import org.junit.Test;

public class BindingResponseTest {
    private static class Call extends ObjectService.CreateDocument {
        static String configured(String base, String url) {
            HttpServletRequest request = (HttpServletRequest) Proxy.newProxyInstance(Call.class.getClassLoader(),
                    new Class<?>[] {HttpServletRequest.class}, (proxy, method, args) -> base);
            return resourceLocation(request, url);
        }

        static String location(String url) {
            return localLocation(url);
        }
    }

    @Test
    public void honorsConfiguredPublicOriginOnly() {
        String base = "https://example.org/cmis/{repositoryId}";
        String path = "/cmis/test/entry?id=a%2Fb";
        assertEquals("https://example.org" + path, Call.configured(base, "https://example.org" + path));
        assertEquals(path, Call.configured(null, "https://example.org" + path));
        assertEquals(path, Call.configured(base, "https://other.invalid" + path));
    }

    @Test
    public void preservesRawResourceAndQuery() {
        String path = "/repo/a%2Fb?id=x%26y&v=1";
        assertEquals(path, Call.location("https://example.org:8443" + path));
        assertEquals(path, Call.location(path));
        assertEquals("/repo", Call.location("https://example.org/repo"));
    }

    @Test(expected = IllegalArgumentException.class)
    public void rejectsAmbiguousPaths() {
        Call.location("https://example.org//other/path");
    }

    @Test
    public void skipsAtMostRemainingBytes() throws Exception {
        ThresholdOutputStream out = new ThresholdOutputStream(null, 1024, -1);
        out.write(new byte[] {1, 2, 3});
        try (InputStream in = out.getInputStream()) {
            assertEquals(1, in.read());
            assertEquals(0, in.skip(-1));
            assertEquals(2, in.skip(Long.MAX_VALUE));
            assertEquals(0, in.skip(1));
            assertEquals(-1, in.read());
        }
    }

    @Test
    public void escapesXmlSubstitutions() {
        String doc = "<a b='<%cmisbase%>' c='<%cmiscore%>' m='<%cmismsg%>'/>";
        String result = CmisWebServicesServlet.renderXml(doc, new UrlBuilder("https://example.org/a&b$1"));
        assertEquals(4, result.split("a&amp;b", -1).length);
        assertFalse(result.contains("<%"));
        assertTrue(result.contains("$1"));
    }

    @Test
    public void omitsInternalErrorDetails() throws Exception {
        StringWriter body = new StringWriter();
        new CmisAtomPubServlet() {
            void render() throws Exception {
                writeHtmlErrorPage(new PrintWriter(body), 500, "runtime", "visible", new Exception("internal"));
            }
        }.render();
        assertTrue(body.toString().contains("visible"));
        assertFalse(body.toString().contains("internal"));
        assertFalse(body.toString().contains("stacktrace"));
    }

    @Test
    public void protectsTransactionCookie() {
        AtomicReference<Cookie> captured = new AtomicReference<>();
        ClassLoader loader = getClass().getClassLoader();
        HttpServletRequest request = (HttpServletRequest) Proxy.newProxyInstance(loader,
                new Class<?>[] {HttpServletRequest.class}, (proxy, method, args) ->
                        method.getName().equals("isSecure") ? Boolean.TRUE : "");
        HttpServletResponse response = (HttpServletResponse) Proxy.newProxyInstance(loader,
                new Class<?>[] {HttpServletResponse.class}, (proxy, method, args) -> {
                    captured.set((Cookie) args[0]);
                    return null;
                });
        new Call().setCookie(request, response, "repo", "token", "value", 60);
        assertTrue(captured.get().isHttpOnly());
        assertTrue(captured.get().getSecure());
    }
}
