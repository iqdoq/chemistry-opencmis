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
package org.apache.chemistry.opencmis.fileshare;

import static org.junit.Assert.*;

import org.junit.Test;

import java.nio.file.Files;
import java.nio.file.Path;

import org.apache.chemistry.opencmis.commons.exceptions.CmisInvalidArgumentException;
import org.junit.Rule;
import org.junit.rules.TemporaryFolder;

public class RepositoryPathTest {
    @Rule
    public TemporaryFolder temp = new TemporaryFolder();

    @Test
    public void limitsResolutionToRepositoryEntries() throws Exception {
        Path root = temp.newFolder().toPath();
        assertEquals(root.resolve("docs/a.txt").toFile(), FileShareRepository.resolveObject(root, "/docs/a.txt"));
        for (String value : new String[] {"relative", "/..", "/.", "//other", "/a//b"}) {
            assertThrows(CmisInvalidArgumentException.class, () -> FileShareRepository.resolveObject(root, value));
        }
    }

    @Test
    public void rejectsLinkedFolders() throws Exception {
        Path root = temp.newFolder().toPath();
        Files.createSymbolicLink(root.resolve("linked"), temp.newFolder().toPath());
        assertThrows(CmisInvalidArgumentException.class, () -> FileShareRepository.resolveObject(root, "/linked/doc"));
    }
}
