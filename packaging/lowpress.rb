class Lowpress < Formula
  include Language::Python::Virtualenv

  desc "One markdown folder, two protocols: static site generator for web and gemini"
  homepage "https://github.com/brennanbrown/lowpress"
  url "https://files.pythonhosted.org/packages/source/l/lowpress/lowpress-0.1.0.tar.gz"
  sha256 "fc58ea9709308deae3d2c0c6531ff7220f537b5977530ec81605b81335ceed5d"
  license "AGPL-3.0-or-later"

  depends_on "lowdown"
  depends_on "python@3.13"

  resource "pyyaml" do
    url "PYYAML_SDIST_URL"
    sha256 "PYYAML_SHA256"
  end

  def install
    virtualenv_install_with_resources
  end

  test do
    system bin/"lowpress", "new", "t", "-y"
    cd "t" do
      system bin/"lowpress"
    end
    assert_predicate testpath/"t/out/www/index.html", :exist?
    assert_predicate testpath/"t/out/gemini/index.gmi", :exist?
  end
end
