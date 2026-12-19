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
package org.apache.chemistry.opencmis.client.bindings.spi.http;

import static org.junit.Assert.*;

import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.KeyStore;
import java.util.concurrent.atomic.AtomicInteger;

import com.sun.net.httpserver.HttpServer;
import org.apache.chemistry.opencmis.client.bindings.impl.CmisBindingsHelper;
import org.apache.chemistry.opencmis.client.bindings.impl.SessionImpl;
import org.apache.chemistry.opencmis.client.bindings.spi.ClientCertificateAuthenticationProvider;
import org.apache.chemistry.opencmis.client.bindings.spi.StandardAuthenticationProvider;
import org.apache.chemistry.opencmis.commons.SessionParameter;
import org.apache.chemistry.opencmis.commons.exceptions.CmisRuntimeException;
import org.apache.chemistry.opencmis.commons.impl.UrlBuilder;
import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

public class ClientTransportTest {
    @Rule
    public TemporaryFolder temp = new TemporaryFolder();

    @Test
    public void clientKeyStoreUsesPlatformTrust() throws Exception {
        Path path = temp.newFile("test.p12").toPath();
        KeyStore store = KeyStore.getInstance("PKCS12");
        store.load(null, null);
        try (OutputStream out = Files.newOutputStream(path)) {
            store.store(out, new char[0]);
        }
        SessionImpl session = new SessionImpl();
        session.put(SessionParameter.CLIENT_CERT_KEYFILE, path.toString());
        session.put(SessionParameter.CLIENT_CERT_PASSPHRASE, "");
        ClientCertificateAuthenticationProvider provider = new ClientCertificateAuthenticationProvider();
        provider.setSession(session);
        assertNotNull(provider.getSSLSocketFactory());
        assertNotNull(provider.getTrustManager());
        session.put(CmisBindingsHelper.AUTHENTICATION_PROVIDER_OBJECT, provider, false);
        assertNotNull(new OkHttpHttpInvoker().createClientBuilder(session).build());
    }

    @Test
    public void rejectsMissingKeyStore() {
        SessionImpl session = new SessionImpl();
        session.put(SessionParameter.CLIENT_CERT_KEYFILE, "relative.p12");
        assertThrows(CmisRuntimeException.class, () -> new ClientCertificateAuthenticationProvider().setSession(session));
    }

    @Test
    public void acceptsWorkingDirectoryKeyStore() throws Exception {
        Path path = Files.createTempFile(Path.of("."), "test-client-", ".p12");
        try {
            KeyStore store = KeyStore.getInstance("PKCS12");
            store.load(null, null);
            try (OutputStream out = Files.newOutputStream(path)) {
                store.store(out, new char[0]);
            }
            SessionImpl session = new SessionImpl();
            session.put(SessionParameter.CLIENT_CERT_KEYFILE, path.toString());
            session.put(SessionParameter.CLIENT_CERT_PASSPHRASE, "");
            ClientCertificateAuthenticationProvider provider = new ClientCertificateAuthenticationProvider();
            provider.setSession(session);
            assertNotNull(provider.getSSLSocketFactory());
        } finally {
            Files.deleteIfExists(path);
        }
    }

    @Test
    public void transportsFollowOnlySameOriginReads() throws Exception {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        AtomicInteger hits = new AtomicInteger();
        server.createContext("/", exchange -> {
            hits.incrementAndGet();
            String path = exchange.getRequestURI().getPath();
            String location = "/different".equals(path) ? "https://example.invalid/" : "/next";
            exchange.getResponseHeaders().set("Location", "/loop".equals(path) ? "/loop" : location);
            exchange.sendResponseHeaders("/next".equals(exchange.getRequestURI().getPath()) ? 204 : 302, -1);
            exchange.close();
        });
        server.start();
        try {
            String base = "http://127.0.0.1:" + server.getAddress().getPort();
            for (HttpInvoker invoker : new HttpInvoker[] {
                    new DefaultHttpInvoker(), new ApacheClientHttpInvoker(), new OkHttpHttpInvoker() }) {
                SessionImpl session = new SessionImpl();
                session.put(SessionParameter.ATOMPUB_URL, base);
                StandardAuthenticationProvider auth = new StandardAuthenticationProvider();
                auth.setSession(session);
                session.put(CmisBindingsHelper.AUTHENTICATION_PROVIDER_OBJECT, auth, false);
                assertStatus(204, invoker.invokeGET(new UrlBuilder(base + "/start"), session));
                assertStatus(302, invoker.invokeGET(new UrlBuilder(base + "/different"), session));
                assertStatus(302, invoker.invokeGET(new UrlBuilder(base + "/loop"), session));
                assertStatus(302, invoker.invokeDELETE(new UrlBuilder(base + "/delete"), session));
            }
            assertEquals(30, hits.get());
        } finally {
            server.stop(0);
        }
    }

    private static void assertStatus(int expected, Response response) throws Exception {
        try {
            assertEquals(expected, response.getResponseCode());
        } finally {
            if (response.getStream() != null) {
                response.getStream().close();
            }
        }
    }
}
