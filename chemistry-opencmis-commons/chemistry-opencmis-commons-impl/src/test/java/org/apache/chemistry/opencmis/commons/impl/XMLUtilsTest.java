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
package org.apache.chemistry.opencmis.commons.impl;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class XMLUtilsTest {
    @Test
    public void preservesXmlCharacters() {
        String text = "Unknown repository ABCxyz09 <&> \t\n\r\uD7FF\uE000\uFFFD"
                + "\uD800\uDC00\uDBFF\uDFFF";
        assertEquals(text, XMLUtils.cleanXmlString(text));
        assertEquals("", XMLUtils.cleanXmlString(""));
    }

    @Test
    public void replacesEachIllegalCharacterWithOneSpace() {
        assertEquals("a     b", XMLUtils.cleanXmlString("a\0\013\037\uFFFE\uFFFFb"));
        assertEquals("a b c", XMLUtils.cleanXmlString("a\uD800b\uDC00c"));
    }
}
